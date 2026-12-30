# 09. QONNX explained: the file your FPGA compiler reads

**Video:** episode 9. **Runs on:** your computer. **Script:** `flows/e09_qonnx.py` (a few seconds). Needs `results/mlp_w2a2_qonnx.onnx` from episode 8 (a copy is already in this repository).

## What you will learn

- What ONNX is, and why plain ONNX is not enough for 2-bit networks.
- The QONNX `Quant` node and its settings.
- How to read our exported graph node by node.
- How to prove the file matches the PyTorch model.

## 1. ONNX and QONNX

ONNX stores a network as **nodes** (operations such as Gemm, Relu, Conv), **tensors** (named edges) and **initializers** (the weights). Plain ONNX is built around 8-bit integers. Our network uses 2-bit and 8-bit values with learned scales, so we need **QONNX**: ONNX plus explicit quantization nodes for any bit width.

| Quant node input/attribute | Meaning |
|---|---|
| x | the tensor to quantize |
| scale | step size |
| zero point | offset (0 for us) |
| bit width | how many bits |
| signed, narrow | integer range |
| rounding mode | e.g. round to nearest |

Other QONNX nodes: `BipolarQuant` (binary −1/+1), `FloatQuant` and `Trunc`.

## 2. Export (already done in episode 8)

```python
from brevitas.export import export_qonnx
export_qonnx(net, torch.randn(1, 784), export_path="mlp_w2a2_qonnx.onnx")
```

Tips: call `net.eval()` first; the example input only sets the shape; keep the export in the same script as the trained weights so the file always matches them.

## 3. Load, clean and read it

```bash
python flows/e09_qonnx.py
```

The core of the script:

```python
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.util.cleanup import cleanup_model
m = cleanup_model(ModelWrapper("results/mlp_w2a2_qonnx.onnx"))
print([n.op_type for n in m.graph.node])
```

It prints the node list (6 Quant, 3 Gemm, 2 Relu) and then two numbers: `200 193`. The first means all 200 test digits give the same answer in the QONNX file as in PyTorch; the second means 193 of those 200 are correct.

The six Quant nodes, read from our file:

| Node | On | Bits | Signed | Narrow | Scale |
|---|---|---|---|---|---|
| Quant_0 | input | 8 | yes | no | 0.00789 |
| Quant_1 | W1 (64 × 784) | 2 | yes | yes | 0.249 |
| Quant_2 | W2 (64 × 64) | 2 | yes | yes | 0.272 |
| Quant_3 | W3 (10 × 64) | 2 | yes | yes | 0.213 |
| Quant_4 | ReLU 1 output | 2 | no | no | 1.064 |
| Quant_5 | ReLU 2 output | 2 | no | no | 1.732 |

So the activations are unsigned 2-bit (0, 1, 2, 3), the weights are signed narrow 2-bit (−1, 0, +1), and the input is signed 8-bit for pixels in 0 to 1.

Weight shapes are stored as (outputs × inputs): 64 × 784, 64 × 64 and 10 × 64.

The file is about 250 KB because the weights are still stored as float32 numbers alongside the Quant nodes; the hardware tools turn them into 2-bit integers.

## 4. Run the file yourself

```python
from qonnx.core.onnx_exec import execute_onnx
for i in range(200):
    out = execute_onnx(m, {"global_in": X[i:i+1]})
    pred.append(int(np.argmax(out["global_out"])))
# compare with net(torch.tensor(X)).argmax(1)
```

The reference chain: PyTorch + Brevitas → QONNX file (checked: 200/200) → FINN or hls4ml model (checked in episodes 11 and 12) → hardware (checked on the board in episode 16).

## 5. You can open the file

Install Netron (`pip install netron`, then `netron results/mlp_w2a2_qonnx_clean.onnx`) to see the graph in your browser.

## When the export does not match

| Cause | Fix |
|---|---|
| Forgot `net.eval()` | export in inference mode |
| Input scaling | 0 to 255 vs 0 to 1: use the same as in training |
| Unsupported layer | check the exporter's documentation |

## Recap

- QONNX = ONNX + Quant nodes: bit width, scale, sign, narrow, rounding.
- `export_qonnx`: one call.
- Our file: 6 Quant, 3 Gemm, 2 Relu; 200 of 200 match PyTorch.

Next: [10_hls.md](10_hls.md)
