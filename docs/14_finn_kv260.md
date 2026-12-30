# 14. FINN end to end: a 2-bit MNIST accelerator for the Kria KV260

**Video:** episode 14. **Runs on:** your computer (Linux/WSL) for the estimates; Vivado/Vitis 2024.2 and Docker for the bitfile.

What is real in this guide:

| Part | Status |
|---|---|
| FINN estimate reports for the KV260 chip (xck26) | **our run**, scripts in `flows/` |
| The input-layer fix and its accuracy | **our run** |
| Full bitfile build and board steps | instructions from the FINN docs; we did not run them (no Vivado) |
| Board results | published FINN results, labelled; not our run |

## 1. The build tool

FINN's `build_dataflow` takes a QONNX model plus a JSON config and runs a list of steps. With the official Docker flow, from inside the FINN repository:

```bash
export FINN_XILINX_PATH=/tools/Xilinx      # where Vivado/Vitis 2024.2 is installed
export FINN_XILINX_VERSION=2024.2
./run-docker.sh build_dataflow <path/to/build_dir/>
```

The build folder must contain `model.onnx` and `dataflow_build_config.json`. Ours is in `finn_build/`:

```json
{
  "output_dir": "output_kv260",
  "synth_clk_period_ns": 10.0,
  "board": "KV260_SOM",
  "shell_flow_type": "vivado_zynq",
  "target_fps": 1000000,
  "mvau_wwidth_max": 80,
  "generate_outputs": ["bitfile", "pynq_driver", "deployment_package"]
}
```

`synth_clk_period_ns: 10.0` means a 100 MHz clock; `target_fps` asks FINN to choose the folding (PE, SIMD) for that throughput.

## 2. Estimates first (our run, no Vivado)

Set up the FINN environment as in [12_finn.md](12_finn.md), then:

```bash
source .venv-finn/bin/activate
export FINN_ROOT=$PWD/build/finn_root
export FINN_BUILD_DIR=$PWD/build/finn_tmp
python flows/e14_input_fix.py        # trains the 2-bit-input variant (about 1 minute)
python flows/e14_finn_estimates.py   # 6 estimate-only builds, a few minutes
python flows/e12_e14_charts.py       # optional: charts in figures/
```

The core of `e14_finn_estimates.py`:

```python
cfg = build.DataflowBuildConfig(
    output_dir=od, target_fps=fps, synth_clk_period_ns=10.0,
    fpga_part="xck26-sfvc784-2LV-c",
    steps=build_cfg.estimate_only_dataflow_steps,
    generate_outputs=[build_cfg.DataflowOutputType.ESTIMATE_REPORTS])
build.build_dataflow_cfg("mlp_w2a2_qonnx.onnx", cfg)
```

Each build writes a folder in `build/finn_estimates/` with `report/estimate_layer_resources.json`, `estimate_network_performance.json` and `auto_folding_config.json` (the PE and SIMD FINN chose).

### First estimate: something is wrong

FINN's plan at 1 million images/s:

| Layer | Folding chosen | Cycles |
|---|---|---|
| Thresholding (input) | PE 8 | 98 |
| MVAU_0 784×64 | PE 32, SIMD 28 | 56 |
| MVAU_1 64×64 | PE 1, SIMD 64 | 64 |
| MVAU_2 64×10 | PE 1, SIMD 8 | 80 |

Resources with the 8-bit input:

| Target images/s | Estimated images/s | BRAM (18 Kb) | LUTs |
|---|---|---|---|
| 10,000 | 13,951 | 405 | 1,452 |
| 100,000 | 111,607 | 405 | 4,246 |
| 1,000,000 | 1,020,408 | 465 | 55,701 |

The K26 has 144 block RAMs of 36 Kb, which is 288 of 18 Kb. **405 does not fit**, even at the slowest target.

### Finding the cause

Per-layer BRAM at 10,000 images/s (`estimate_layer_resources.json`):

| Layer | BRAM (18 Kb) |
|---|---|
| Thresholding (input) | 394 |
| MVAU_0 | 7 |
| MVAU_1 | 1 |
| MVAU_2 | 1 |
| Mul, Add | 2 |

The input layer turns each 8-bit pixel into the next layer's levels using thresholds stored per pixel: 784 pixels × 255 thresholds. That table is huge.

### The one-line fix

In `flows/e14_input_fix.py` the input is quantized to 2 bits instead of 8:

```python
qnn.QuantIdentity(bit_width=8, return_quant_tensor=True)   # before
qnn.QuantIdentity(bit_width=2, return_quant_tensor=True)   # after
```

MNIST accuracy: 95.1 % → 94.8 % (our run, 10,000 digits). Resources now:

| Target images/s | Estimated images/s | BRAM (18 Kb) | LUTs |
|---|---|---|---|
| 10,000 | 13,951 | 17 | 1,063 |
| 100,000 | 111,607 | 17 | 1,808 |
| 1,000,000 | 1,020,408 | 57 | 15,686 |

At 1 million images/s FINN estimates a latency of 3.18 µs (318 cycles at 100 MHz). Lessons: read the per-layer report, the input layer is often the surprise, and estimates take seconds, before hours of Vivado.

## 3. The full build (needs Vivado/Vitis 2024.2; not run by us)

1. Install Docker and Vivado/Vitis 2024.2 on Linux (or WSL2). The free BASIC Vivado tier covers Kria parts.
2. Clone FINN and check out a release that matches 2024.2 (see the FINN docs).
3. Make a build folder:

```bash
mkdir -p ~/finn_kv260
cp results/mlp_w2a2_in2_qonnx.onnx ~/finn_kv260/model.onnx
cp finn_build/dataflow_build_config.json ~/finn_kv260/
```

4. From the FINN folder: `./run-docker.sh build_dataflow ~/finn_kv260`
5. The build streamlines the model, converts to hardware layers, folds for `target_fps`, generates HLS/RTL per layer, stitches the IP with a DMA and the Zynq shell, then runs Vivado synthesis and place and route. Expect it to take a long time and need 8 to 16 GB of RAM.

Outputs (FINN command line docs):

| Folder | Contents |
|---|---|
| `report/` | estimates, post-synthesis resources, timing |
| `bitfile/` | `finn-accel.bit` + `.hwh` |
| `driver/` | `driver.py` (the PYNQ driver) |
| `deploy/` | bitfile + driver, ready to copy to the board |

### Before trusting a bitfile

- Timing report: met at your clock, no negative slack. If timing fails, try a slower clock first (for example 12.5 ns).
- Resource report: compare with the estimates above.

## 4. Deploying (following FINN's cybersecurity example)

Pack the `deploy` folder with your test data, copy it to the board and run it (full board setup in [15_on_the_board.md](15_on_the_board.md)):

```bash
cd ~/finn_kv260/output_kv260
zip -r deploy-on-pynq.zip deploy
scp deploy-on-pynq.zip ubuntu@<board-ip>:~/
```

On the board:

```bash
unzip deploy-on-pynq.zip -d finn-mnist
cd finn-mnist/deploy/driver
sudo python3 driver.py --exec_mode throughput_test \
     --bitfile ../bitfile/finn-accel.bit --batchsize 1000
cat nw_metrics.txt
```

For accuracy, FINN's examples load the test set, reshape it to the driver's expected input shape and datatype (see `io_shape_dict` at the top of `driver.py`), call the accelerator in batches and compare with the labels. Your target: the same accuracy as the QONNX model in software (94.8 %). If it differs, check the input scaling and packing first.

FINN's published board results for its cybersecurity MLP (as printed in the FINN notebook; not our run):

| Item | Value |
|---|---|
| Final accuracy | 91.868293 % |
| throughput[images/s] | 943,176 |
| fclk | 100 MHz |
| batch_size | 1,000 |

## Recap

- `build_dataflow`: model + JSON config.
- Estimates first: seconds, no Vivado.
- 8-bit input: 394 BRAMs in one layer. 2-bit input: 17 BRAMs in total, 94.8 % accuracy.
- The full build gives a bitfile, a driver and a deploy package.

Next: [15_on_the_board.md](15_on_the_board.md)
