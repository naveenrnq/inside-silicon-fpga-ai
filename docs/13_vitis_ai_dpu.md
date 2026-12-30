# 13. Vitis AI and the DPU: running big networks on Zynq UltraScale+

**Video:** episode 13. **Runs on:** reading; running needs a supported board (KV260, ZCU104, Ultra96) and, for compiling your own models, the Vitis AI Docker. We did not run a DPU ourselves: every DPU number below is a published output from AMD's open source DPU-PYNQ repository.

## What you will learn

- What the DPU is and how it runs a network.
- The Vitis AI flow: quantize, compile, deploy.
- The honest version status in 2026.
- When to choose the DPU and when to choose FINN.

## 1. The DPU (DPUCZDX8G)

A soft AI processor placed in the PL. It runs compiled network instructions using 8-bit integers. Weights and instructions live in DDR; the DPU fetches one layer at a time, computes, writes features back to DDR, then moves to the next layer.

| Size name | Peak operations per clock |
|---|---|
| B512 | 512 |
| B1024 | 1,024 |
| B2304 | 2,304 |
| B4096 | 4,096 |

## 2. The Vitis AI flow

1. Train in TensorFlow or PyTorch.
2. **Quantize** to INT8 using a calibration set (a few hundred to a thousand images).
3. **Compile** for your exact DPU configuration (its `arch.json`) → a `.xmodel` file.
4. Copy the `.xmodel` to the board.
5. Run it with a DPU runner from Python or C++.

The compiler splits the graph: a **DPU subgraph** for supported layers and **CPU subgraphs** for the rest (softmax, for example), which your own code runs.

As published in DPU-PYNQ's `host/train_mnist_model.ipynb` (Vitis AI 2.5 Docker), quantizing and compiling for the KV260:

```python
quantizer = vitis_quantize.VitisQuantizer(model)
quantized_model = quantizer.quantize_model(calib_dataset=x_test[1:1024],
                                           weight_bit=8, activation_bit=8)
```

```bash
vai_c_tensorflow2 \
    --model ./tf2_mnist_classifier_quantized.h5 \
    --arch /opt/vitis_ai/compiler/arch/DPUCZDX8G/KV260/arch.json \
    --output_dir . \
    --net_name mnist_classifier
```

Published output: target architecture `DPUCZDX8G_ISA0_B4096_MAX_BG2`, 3 subgraphs of which 1 runs on the DPU.

## 3. Running on the board with DPU-PYNQ

On a PYNQ board (from the DPU-PYNQ README):

```bash
pip3 install pynq-dpu --no-build-isolation
cd $PYNQ_JUPYTER_NOTEBOOKS
pynq get-notebooks pynq-dpu -p .
```

Then, from the `dpu_mnist_classifier.ipynb` notebook:

```python
from pynq_dpu import DpuOverlay
overlay = DpuOverlay("dpu.bit")
overlay.load_model("dpu_mnist_classifier.xmodel")

dpu = overlay.runner
inputTensors = dpu.get_input_tensors()
outputTensors = dpu.get_output_tensors()
# for each image: fill the input buffer, then
job_id = dpu.execute_async(input_data, output_data)
dpu.wait(job_id)
```

Published result from that notebook (not our run; the notebook does not name the board):

| Item | Value |
|---|---|
| Images | 10,000 |
| Accuracy | 0.9871 |
| Time | 3.6281 s |
| Throughput (as printed) | 2756.2394 FPS |

That throughput includes Python's per-image loop, so it is not the DPU's raw speed. Episode 16 shows how to read numbers like this.

## 4. Versions in 2026 (as documented)

| Item | Status |
|---|---|
| DPU-PYNQ | PYNQ 3.0 + Vitis AI 2.5; repository archived Aug 2025 |
| Vitis AI 3.5 | last full Zynq UltraScale+ release in the docs table (Vivado 2023.1) |
| Vitis AI 5.0 table | also lists DPUCZDX8G IP 4.1 with 2025.1 tools |
| Vitis AI 5.1 (current) | focused on Versal NPU |

Practical advice: **match versions exactly.** An `.xmodel` must be compiled for the same `arch.json` and Vitis AI version as the DPU overlay on your board.

## 5. DPU vs FINN

| | DPU (Vitis AI) | FINN |
|---|---|---|
| Networks | big CNNs, many supported ops | small, low-bit networks |
| Bits | 8-bit | 1 to 8 bits |
| Weights | in DDR | on chip |
| New model | recompile the `.xmodel` only | rebuild the bitstream |
| Best at | flexibility | throughput, latency |

## 6. Getting a DPU into the fabric

- **Use a prebuilt overlay:** DPU-PYNQ ships `.bit`, `.hwh` and `.xclbin` files per board. Easiest start.
- **Build it:** add the DPU IP in Vivado/Vitis, following AMD's DPU product guide.

Either way, compile your models for that DPU's `arch.json`. A safe order: run the prebuilt notebooks unchanged → compile a model-zoo network → your own trained model → your own DPU configuration (only if needed).

## Recap

- DPUCZDX8G: a soft 8-bit AI processor; B4096 = 4,096 peak operations per clock.
- Quantize, compile to `.xmodel`, run with a runner.
- DPU-PYNQ is archived (Vitis AI 2.5); match versions exactly.
- DPU: flexible. FINN: fast and lean.

Next: [14_finn_kv260.md](14_finn_kv260.md)
