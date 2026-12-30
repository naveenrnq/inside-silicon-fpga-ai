# 08. Quantization-aware training with Brevitas: 2-bit weights that still work

**Video:** episode 8. **Runs on:** your computer. **Script:** `flows/e08_brevitas_qat.py` (about 1 to 2 minutes). Run episode 7's script first; this one reads `results/e07.json` for the comparison.

## What you will learn

- Fake quantization and the straight-through estimator.
- How to write a quantized network with Brevitas.
- Why QAT rescues 2-bit networks.
- How to export the trained network to QONNX for the hardware tools.

## 1. Fake quantization

One training step: keep float weights (for learning) → round them to 2 bits → forward pass with the rounded weights → loss on the rounded network → the gradient updates the float weights. Rounding has zero gradient almost everywhere, so the **straight-through estimator** simply passes the gradient through the rounding step as if it were not there.

Example with 2-bit weights and scale 0.272:

| Float w | w / scale | Rounded | Value used |
|---|---|---|---|
| 0.19 | 0.70 | +1 | 0.272 |
| 0.10 | 0.37 | 0 | 0 |
| −0.45 | −1.65 | −1 (clipped) | −0.272 |

What gets quantized: the input (8 bits), the weights (8, 4, 3 or 2 bits), and the ReLU outputs (same bits, with a learned scale).

## 2. The network in Brevitas

```python
import brevitas.nn as qnn
import torch.nn as nn

def qmlp(b):
    return nn.Sequential(
        qnn.QuantIdentity(bit_width=8, return_quant_tensor=True),   # pixels become 8-bit
        qnn.QuantLinear(784, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True),
        qnn.QuantLinear(64, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True),
        qnn.QuantLinear(64, 10, bias=True, weight_bit_width=b))
```

The training loop is ordinary PyTorch:

```python
opt = torch.optim.Adam(net.parameters(), 1e-3)
for ep in range(5):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 128):
        idx = perm[i:i + 128]
        opt.zero_grad()
        loss = F.cross_entropy(net(Xtr[idx]), Ytr[idx])
        loss.backward()
        opt.step()
```

## 3. Run it

```bash
python flows/e08_brevitas_qat.py
```

It trains at 8, 4, 3 and 2 bits and prints one line per width, for example:

```
{'bits': 2, 'qat_acc': 0.9514, 'ptq_acc': 0.0889, 'train_s': 13.2}
```

Files it writes in `results/`:

| File | What |
|---|---|
| `e08.json` | accuracies and the 2-bit weight histogram |
| `mlp_w2a2.pt`, `mlp_w4a4.pt` | trained weights (PyTorch) |
| `mlp_w2a2_qonnx.onnx`, `mlp_w4a4_qonnx.onnx` | the QONNX hand-off files for episodes 9, 11, 12 and 14 |

Our results (MNIST test accuracy, %):

| Bits | Round after training | Brevitas QAT |
|---|---|---|
| 8 | 96.5 | 96.5 |
| 4 | 96.1 | 96.6 |
| 3 | 90.8 | 96.2 |
| 2 | 8.9 | 95.1 |

## 4. Inside the 2-bit weights

In the second layer, the 4,096 weights are −1 (547 of them), 0 (2,802, about 68 %) and +1 (747). So most "multiplies" are skips, and the rest are an add or a subtract. No multipliers at all. See `figures/e08_w2_hist.png`.

Worked example, one neuron with four inputs: inputs (3, 0, 2, 1), weights (+1, −1, 0, +1) → products (+3, 0, 0, +1) → sum 4.

## 5. The hand-off

```python
from brevitas.export import export_qonnx
export_qonnx(net, torch.randn(1, 784), export_path="mlp_w2a2_qonnx.onnx")
```

Brevitas (this episode) → QONNX file (episode 9) → FINN or hls4ml (episodes 11, 12, 14) → bitstream + driver → board (episodes 15, 16).

## Honest limits

MNIST is easy; harder datasets lose more accuracy at 2 bits. We trained for only 5 epochs with one random seed. Speed and resources come in later episodes.

## Try it yourself

1. Try 1-bit weights (look up binary weight quantizers in the Brevitas docs). How much accuracy is left?
2. Keep the weights at 2 bits but raise the activations to 4 bits. Which matters more?
3. Change the seed in `seed(0)` and run again. How much does 2-bit accuracy move between seeds?

## Recap

- Rounding after training at 2 bits: 8.9 %. Training with fake quantization: 95.1 %.
- The straight-through estimator keeps gradients alive.
- Brevitas: `QuantLinear` and `QuantReLU`, a normal PyTorch loop.
- 2-bit weights: 68 % zeros, no multipliers.

Next: [09_qonnx.md](09_qonnx.md)
