# 11. hls4ml: from PyTorch to FPGA C++ in minutes, and the precision trap

**Video:** episode 11. **Runs on:** your computer with `g++`. **Script:** `flows/e11_hls4ml.py` (about 1 to 2 minutes).

## What you will learn

- How hls4ml converts a trained network into HLS C++.
- How to emulate the hardware bit-accurately on your CPU, for free.
- Why the rounding mode matters as much as the bit width.
- What the reuse factor does, and the road to a real board.

## 1. What hls4ml is

hls4ml comes from the physics community (LHC trigger systems, where decisions take microseconds). It reads Keras, PyTorch or QONNX models and writes an HLS C++ project.

## 2. Convert and compile

```python
import hls4ml
cfg = hls4ml.utils.config_from_pytorch_model(
    net, (784,), granularity="model",
    default_precision="ap_fixed<16,6>")
h = hls4ml.converters.convert_from_pytorch_model(
    net, hls_config=cfg, output_dir=od,
    backend="Vitis", part="xck26-sfvc784-2LV-c")
h.compile()                 # g++ builds the HLS C++ for emulation
y = h.predict(Xte)          # bit-accurate, on your CPU
```

`compile()` takes about 4 to 6 seconds each time on our CPU.

## 3. Run the precision sweep

```bash
source .venv/bin/activate
python flows/e11_hls4ml.py
```

The script trains a float 784-64-64-10 network (5 epochs), then converts and emulates it at six precisions on 2,000 test digits. The generated projects go into `build/hls4ml/` so you can open them. It prints one line per precision, for example:

```
{'precision': 'ap_fixed<8,3,AP_RND,AP_SAT>', 'acc': 0.945, 'compile_s': 4.35}
```

Our results:

| Type | Accuracy |
|---|---|
| PyTorch float32 | 95.9 % |
| ap_fixed<16,6> | 95.8 % |
| ap_fixed<12,5> | 94.1 % |
| ap_fixed<10,4> | 71.4 % |
| ap_fixed<10,4,AP_RND,AP_SAT> | 96.0 % |
| ap_fixed<8,3> | 15.9 % |
| ap_fixed<8,3,AP_RND,AP_SAT> | 94.5 % |

The same 8 bits, with two more words:

```python
default_precision = "ap_fixed<8,3>"                # truncate, wrap: 15.9 %
default_precision = "ap_fixed<8,3,AP_RND,AP_SAT>"  # round, saturate: 94.5 %
```

This is the "precision trap": with the default truncation, small widths look hopeless, but rounding and saturation recover almost everything. Always emulate first: it takes seconds.

## 4. What it generates

Look inside `build/hls4ml/<precision>/firmware/myproject.cpp`:

```cpp
void myproject(input_t input_1[784], result_t layer6_out[10]) {
    #pragma HLS ARRAY_RESHAPE variable=input_1 complete dim=0
    #pragma HLS PIPELINE
    ...
    nnet::dense<input_t, layer2_t, config2>(input_1, layer2_out, w2, b2);
    nnet::relu<layer2_t, layer3_t, relu_config3>(layer2_out, layer3_out);
    nnet::dense<layer3_t, layer4_t, config4>(layer3_out, layer4_out, w4, b4);
    ...
```

The project also contains `build_prj.tcl`, which Vitis HLS runs if you have it installed.

## 5. Reuse factor

The reuse factor says how many times each multiplier is used per inference (our arithmetic for 54,912 MACs):

| Reuse factor | Multipliers | Cycles per layer, roughly |
|---|---|---|
| 1 | 54,912 | 1 |
| 4 | 13,728 | 4 |
| 16 | 3,432 | 16 |
| 64 | 858 | 64 |

Even the KV260 has only about 1,200 DSP slices, so a fully parallel version of this small network does not fit; a reuse factor around 64 does. Other knobs: `Strategy` (Latency or Resource) and `IOType` (`io_parallel` or `io_stream`). Real numbers come from the Vitis HLS reports.

## 6. Per-layer precision

```python
cfg = hls4ml.utils.config_from_pytorch_model(net, (784,), granularity='name')
# then set types per layer, for example:
# cfg['LayerName']['_0']['Precision']['weight'] = 'ap_fixed<8,3,AP_RND,AP_SAT>'
```

For very low bit widths, train with Brevitas (episode 8), export QONNX (episode 9) and let hls4ml read the bit widths from the file.

## 7. To a board (needs Vivado)

hls4ml's **VivadoAccelerator** backend builds a complete PYNQ overlay. Boards listed in its docs: `pynq-z2`, `zcu102`, and Alveo U50/U200/U250/U280. Steps from the hls4ml docs:

1. Convert with `backend="VivadoAccelerator", board="pynq-z2"`.
2. `h.build(bitfile=True)` (runs Vivado; takes a while).
3. Copy the `.bit`, `.hwh` and `axi_stream_driver.py` to the board.
4. On the board:

```python
from axi_stream_driver import NeuralNetworkOverlay
nn = NeuralNetworkOverlay('hls4ml_nn.bit', X.shape, y_shape)
y_hw, latency, throughput = nn.predict(X, profile=True)
```

What each step tells you:

| Step | Tells you |
|---|---|
| hls4ml emulation | exact outputs, accuracy |
| Vitis HLS synthesis | estimated resources, latency |
| Vivado place and route | real resources, timing, bitstream |

A good workflow: train → emulate many precisions (minutes) → pick the best one or two → synthesise → build the bitstream.

## Try it yourself

1. Add `ap_fixed<6,3,AP_RND,AP_SAT>` to the list. Where does accuracy finally collapse?
2. Use `granularity="name"` and give the first layer more bits than the others.

## Recap

- hls4ml turns a model into HLS C++; `compile` + `predict` give bit-accurate results for free.
- 8-bit truncate: 15.9 %; round + saturate: 94.5 %.
- Reuse factor trades multipliers (54,912 → 858) for cycles.

Next: [12_finn.md](12_finn.md)
