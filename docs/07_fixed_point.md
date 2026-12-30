# 07. Neural network maths in fixed point: INT8, INT4, and why 2 bits breaks

**Video:** episode 7. **Runs on:** your computer. **Script:** `flows/e07_fixed_point.py` (about 1 minute).

## What you will learn

- Why hardware prefers integers to floats.
- How a scale turns integers back into real numbers.
- How wide the accumulator must be.
- What happens when you round a trained network to fewer and fewer bits.

## 1. Why integers

From the same 45 nm energy table as episode 1: an 8-bit integer multiply costs 0.2 pJ, a 32-bit float multiply 3.7 pJ, about 18 times more. On an FPGA, an FP32 multiplier needs DSPs plus many LUTs, an INT8 multiplier is part of one DSP slice, and an INT2 multiplier is a few LUTs.

## 2. Scale

`real value = scale × integer`. With n bits, a signed narrow range gives:

| Bits | Range | Levels |
|---|---|---|
| 8 | −127 to +127 | 255 |
| 4 | −7 to +7 | 15 |
| 3 | −3 to +3 | 7 |
| 2 | −1 to +1 | 3 |

The two quantizers in the script:

```python
def qsym(t, bits):   # weights: signed, symmetric
    qmax = 2 ** (bits - 1) - 1; s = t.abs().max() / qmax
    return torch.clamp(torch.round(t / s), -qmax, qmax) * s

def qact(t, bits, maxv):   # after ReLU: unsigned
    qmax = 2 ** bits - 1; s = maxv / qmax
    return torch.clamp(torch.round(t / s), 0, qmax) * s
```

## 3. A dot product in INT8, by hand

Four activations and four weights from our network (scale 1/127 for both):

| | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| activation a | 0.086 | 0.237 | 0.801 | 0.582 |
| weight w | −0.812 | −0.134 | −0.042 | −0.681 |
| q_a = round(a × 127) | 11 | 30 | 102 | 74 |
| q_w = round(w × 127) | −103 | −17 | −5 | −86 |

Integer sum: 11×(−103) + 30×(−17) + 102×(−5) + 74×(−86) = −1133 − 510 − 510 − 6364 = −8517.
Back to a real number: −8517 × (1/127) × (1/127) ≈ −0.528. The exact float answer is −0.532, so the 8-bit result is off by less than 1 %. All the multiplies are integers; the scales are applied once at the end.

## 4. How wide must the sum be?

Each 8-bit × 8-bit product needs up to 16 bits. Adding 784 of them needs about log2(784) ≈ 10 more bits, so the accumulator needs about 26 bits. Too few bits there causes overflow and wrap-around; truncation instead of rounding adds a bias (episodes 10 and 11).

## 5. Run the experiment

```bash
source .venv/bin/activate
python flows/e07_fixed_point.py
```

What it does: trains the 784-64-64-10 network in float32 for 5 epochs → calibrates the activation ranges → rounds weights and activations to n bits → tests on all 10,000 test digits → repeats for n = 16, 8, 6, 5, 4, 3, 2.

What you should see (our run):

```
16 0.9658
8  0.9654
6  0.9652
5  0.9661
4  0.9608
3  0.9078
2  0.0889
result .../results/e07.json
asset  .../figures/e07_ptq_bits.png
```

| Bits | Accuracy |
|---|---|
| float32 | 96.6 % |
| 8 | 96.5 % |
| 4 | 96.1 % |
| 3 | 90.8 % |
| 2 | 8.9 % (no better than guessing) |

Open `figures/e07_ptq_bits.png` to see the curve.

## 6. Why 2 bits breaks, and two ways to fix it

With only −1, 0, +1 available, most small weights become 0 and the balance between them is lost. Fixes:

- **Finer scales:** one scale per output channel instead of one per layer (a few extra multipliers at the end).
- **Train with rounding:** quantization-aware training, next episode.

Overflow behaviour matters too (8-bit signed):

| Operation | Wrap around | Saturate |
|---|---|---|
| 127 + 1 | −128 | 127 |
| 100 + 100 | −56 | 127 |
| −100 − 100 | 56 | −128 |

## Try it yourself

1. In `e07_fixed_point.py`, quantize only the weights (leave activations in float). Which bit width breaks first now?
2. Change `qsym` to use one scale per output row (`t.abs().amax(dim=1, keepdim=True)`). How much does 3-bit and 2-bit accuracy improve?
3. Train for 10 epochs instead of 5. Does rounding after training get better or worse?

## Recap

- An INT8 multiply is about 18 times cheaper than FP32.
- real value = scale × integer; integer MACs, one scale at the end.
- The accumulator needs about 26 bits for 784 inputs.
- Rounding after training: fine down to 4 bits, broken at 2.

Next: [08_brevitas_qat.md](08_brevitas_qat.md)
