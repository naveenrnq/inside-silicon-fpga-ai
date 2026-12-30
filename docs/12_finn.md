# 12. FINN explained: one custom circuit per layer, folding, PE and SIMD

**Video:** episode 12. **Runs on:** Linux or WSL2 (FINN does not run on plain Windows or macOS). **Script:** `flows/e12_finn_python.py` (under a minute). No Vivado needed for this episode.

## What you will learn

- What FINN is and how dataflow differs from one big engine.
- Streamlining: how scales and biases become integer thresholds.
- The MVAU hardware block, and the PE and SIMD folding knobs.
- How to work out throughput by hand.

## 1. What FINN is

FINN is an open source compiler from AMD Research. Input: a QONNX file from Brevitas. Output: a custom **dataflow** accelerator, with one hardware block per layer.

| | One general engine (e.g. the DPU) | Dataflow (FINN) |
|---|---|---|
| Hardware | shared by all layers | one block per layer |
| Weights | fetched from DDR | stored on chip, per layer |
| Fits | any network size | networks that fit on chip |
| Strength | flexibility | throughput, latency |

Layers work like an assembly line: while image 1 is in layer 3, image 2 is in layer 2 and image 3 in layer 1.

## 2. Set up the FINN environment (once)

FINN needs its own Python environment because it pins a specific QONNX version. From the repository folder:

```bash
bash tools/setup_finn_env.sh
```

This creates `.venv-finn`, installs FINN from GitHub at the commit we used, installs the packages in `requirements-finn.txt`, and applies one tiny compatibility patch (`tools/patch_finn_numpy.py`, a `float()` cast that newer numpy needs). Then, in every new terminal:

```bash
source .venv-finn/bin/activate
export FINN_ROOT=$PWD/build/finn_root
export FINN_BUILD_DIR=$PWD/build/finn_tmp
```

Note: the official way to run FINN is its Docker container (`./run-docker.sh` inside the FINN repository). We used a plain pip install with Python 3.13 so everything ran without Docker or Vivado; for building real bitfiles (episode 14) use the official Docker flow.

## 3. Run it

```bash
python flows/e12_finn_python.py
```

The script takes `results/mlp_w2a2_qonnx.onnx` and:

1. converts QONNX to FINN-ONNX (`ConvertQONNXtoFINN`);
2. **streamlines** it: moves the scales and biases until they can be absorbed into integer thresholds;
3. runs the streamlined graph on 300 test digits in Python;
4. converts it into FINN **hardware layers** (Thresholding and three MVAUs) and checks the hardware-layer graph gives the same answers;
5. works out the cycles per image for four folding choices.

It prints the node lists, the MVAU details, then `0.96 300`: 96 % accuracy on 300 digits, and 300 of 300 answers identical between the streamlined graph and the hardware-layer graph.

## 4. Streamlining: scales become thresholds

After a quantized ReLU, the output is just "how many thresholds did the integer sum pass?". Example with thresholds 5, 12 and 20:

| Integer sum | Thresholds passed | Output |
|---|---|---|
| 3 | none | 0 |
| 8 | 5 | 1 |
| 14 | 5, 12 | 2 |
| 25 | 5, 12, 20 | 3 |

So no multiplies by scales are needed in hardware: only integer MACs and comparisons.

Node lists from our run:

- FINN-ONNX: MultiThreshold, Add, Mul, MatMul, ... (16 nodes)
- Streamlined: MultiThreshold, MatMul, MultiThreshold, MatMul, MultiThreshold, MatMul, Mul, Add
- Hardware layers: Thresholding, MVAU, MVAU, MVAU, Mul, Add

## 5. The MVAUs

| Unit | MW (inputs) | MH (outputs) | Weights | Input | Output |
|---|---|---|---|---|---|
| MVAU_0 | 784 | 64 | INT2 | INT8 | UINT2 |
| MVAU_1 | 64 | 64 | INT2 | UINT2 | UINT2 |
| MVAU_2 | 64 | 10 | INT2 | UINT2 | INT32 |

## 6. PE and SIMD: folding by hand

- **PE**: how many output neurons are computed in parallel.
- **SIMD**: how many inputs each PE takes per clock.
- PE × SIMD = MACs per clock for that layer.

Cycles per image for one MVAU = (MH / PE) × (MW / SIMD). The slowest layer sets the throughput, so **balance the layers**.

Our four choices at 100 MHz:

| Choice | PE, SIMD per layer | Cycles per layer | Images/s | MAC lanes |
|---|---|---|---|---|
| fully folded | (1,1) (1,1) (1,1) | 50,176 / 4,096 / 640 | 1,993 | 3 |
| only layer 1 fast | (16,49) (1,1) (1,1) | 64 / 4,096 / 640 | 24,414 | 786 |
| balanced at 64 | (16,49) (8,8) (10,1) | 64 / 64 / 64 | 1,562,500 | 858 |
| balanced at 16 | (32,98) (16,16) (10,4) | 16 / 16 / 16 | 6,250,000 | 3,432 |

Speeding up only layer 1 helps little, because layer 2 becomes the bottleneck. Balancing at 64 cycles is about 800 times faster than fully folded with about 860 MAC lanes, and 2-bit MACs are just a few LUTs each.

This arithmetic ignores weight and threshold storage, the input stream and software overhead; FINN's estimates in episode 14 include more of that.

## 7. Where the weights live, and FIFOs

Each MVAU keeps its weights on chip (LUTs, BRAM or URAM depending on size). FIFOs between layers absorb bursts; too small and the pipeline stalls. FINN sizes them during the build.

## hls4ml vs FINN

| | hls4ml | FINN |
|---|---|---|
| Parallelism knob | reuse factor | PE and SIMD (folding) |
| Default focus | latency | throughput |
| Activations | fixed point | thresholds |
| Input format | Keras, PyTorch, QONNX | QONNX |

## Try it yourself

1. Add your own folding choice to the list at the bottom of the script. Can you reach 1 million images/s with fewer MAC lanes than 858?
2. Run the script on `results/mlp_w4a4_qonnx.onnx` (the 4-bit model). How many thresholds does each MultiThreshold have now?

## Recap

- Dataflow: one engine per layer, weights on chip.
- Streamlining turns scales into thresholds.
- MVAU cycles = (MH/PE) × (MW/SIMD); balance the layers.
- Our run: 300 of 300 agree, 96 % accuracy.

Next: [13_vitis_ai_dpu.md](13_vitis_ai_dpu.md)
