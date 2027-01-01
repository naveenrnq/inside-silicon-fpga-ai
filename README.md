# AI on FPGAs: Neural Networks on PYNQ and Zynq UltraScale+

Code and step by step guides for the Inside Silicon video series **AI on FPGAs** (16 episodes).

You will train a small neural network, shrink its numbers down to 2 bits, turn it into FPGA hardware with three different open source tool flows (hls4ml, FINN and Vitis AI), and learn exactly how to put the result on a real board (PYNQ-Z2 or Kria KV260) and measure it honestly.

**You do not need an FPGA board or any paid software for most of this.** Episodes 1 to 13 and the FINN estimates in episode 14 run on an ordinary computer. A board is only needed for the very last steps (episodes 15 and 16).

## Watch the series

All 16 episodes are in one YouTube playlist on Inside Silicon: [AI on FPGAs: Neural Networks on PYNQ and Zynq UltraScale+](https://www.youtube.com/playlist?list=PLEmAQ3K7IRwY)

Each guide below goes with the episode of the same number, so you can watch an episode and then follow its guide.

## Start here

If you have never used Python, Git or a terminal before, read these first, in order:

1. [docs/00_getting_started.md](docs/00_getting_started.md): install Python and Git, download this repository, set up a virtual environment, and run your first script.
2. [docs/glossary.md](docs/glossary.md): every word you will meet (LUT, DSP, AXI, QONNX, folding...) explained in one or two lines.

Then follow the episode guides. Each guide has: what you will learn, what you need, the exact commands to type, what you should see, and what to try next.

## Episode guides

| # | Guide | Runs on | What you do |
|---|---|---|---|
| 1 | [Why run AI on an FPGA?](docs/01_why_fpga.md) | reading | CPU vs GPU vs FPGA vs ASIC, where energy goes |
| 2 | [Inside an FPGA](docs/02_inside_an_fpga.md) | reading | LUTs, flip-flops, DSP slices, block RAM; a fit check |
| 3 | [Zynq explained](docs/03_zynq.md) | reading | ARM cores (PS) plus FPGA fabric (PL) on one chip |
| 4 | [AXI, AXI-Stream and DMA](docs/04_axi_dma.md) | reading | how the CPU talks to your accelerator |
| 5 | [Which board, which tools](docs/05_boards_and_tools.md) | reading | PYNQ-Z2 vs KV260 vs ZCU104, free Vivado tier |
| 6 | [PYNQ and overlays](docs/06_pynq_overlays.md) | reading (board optional) | load hardware from Python |
| 7 | [Fixed point maths](docs/07_fixed_point.md) | your computer | round a trained network from 16 down to 2 bits |
| 8 | [Quantization-aware training with Brevitas](docs/08_brevitas_qat.md) | your computer | train a 2-bit network that still works |
| 9 | [QONNX](docs/09_qonnx.md) | your computer | export, read and check the hand-off file |
| 10 | [High-level synthesis (HLS)](docs/10_hls.md) | your computer (g++) | C simulation of a dense layer, truncate vs round |
| 11 | [hls4ml](docs/11_hls4ml.md) | your computer | PyTorch to HLS C++, bit-accurate emulation |
| 12 | [FINN explained](docs/12_finn.md) | your computer (Linux/WSL) | streamline, hardware layers, folding |
| 13 | [Vitis AI and the DPU](docs/13_vitis_ai_dpu.md) | reading, board for running | the big-network path |
| 14 | [FINN end to end for the KV260](docs/14_finn_kv260.md) | your computer, Vivado for the bitfile | estimates, the input-layer fix, the full build |
| 15 | [Programming the board](docs/15_on_the_board.md) | PYNQ-Z2 or KV260 | SD card, boot, copy files, run, troubleshoot |
| 16 | [Measuring honestly](docs/16_measuring.md) | your computer, then your board | latency, throughput, a fair comparison |

## What is in this repository

```
flows/          Python scripts, one per hands-on episode (e07 ... e16)
hls/            HLS-style C++ dense layer and its test bench (episode 10)
finn_build/     FINN build configuration for the Kria KV260 (episode 14)
tools/          FINN environment setup script and a small compatibility patch
results/        our own results (JSON), trained weights (.pt) and QONNX files
docs/           the step by step guides
figures/        charts the scripts draw (created when you run them)
data/           MNIST is downloaded here the first time (created automatically)
```

Every number labelled "our run" in the videos comes from these scripts, run on a 4-core cloud CPU with no FPGA board and no AMD tools. Results and board numbers from AMD's open source repositories are always labelled as published results, not our runs.

## Quick start (if you already know Python)

```bash
git clone <this repository's URL>
cd inside-silicon-fpga-ai
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python flows/e07_fixed_point.py    # downloads MNIST, trains, prints accuracy per bit width
python flows/e08_brevitas_qat.py   # quantization-aware training, writes the QONNX files
python flows/e09_qonnx.py
python flows/e11_hls4ml.py         # needs g++ (Linux, macOS, or WSL on Windows)
```

FINN (episodes 12 and 14) has its own environment: see [docs/12_finn.md](docs/12_finn.md).

## Versions we used (Dec 2026)

Python 3.13, torch 2.16, brevitas 0.13.4, qonnx 1.0.0, hls4ml 1.4.0, onnx 1.24, onnxruntime 1.32, g++ 13. FINN from its main branch (commit 893210c) with qonnx at FINN's pinned commit 4c1f9b4. Newer versions usually work; if something breaks, install exactly these.


## Questions and ideas for new videos

Stuck on a step, or want a topic covered next? Post it in the comments under any episode on YouTube, or [open an issue](https://github.com/naveenrnq/inside-silicon-fpga-ai/issues) here. The most asked questions will become the next videos.

## Licence

Our own code and guides are released under the [Apache License 2.0](LICENSE). You can use, change and share them, including in your own projects, as long as you keep the licence and copyright notice. Third-party tools and material keep their own licences, listed in [CREDITS_AND_LICENSES.md](CREDITS_AND_LICENSES.md).

Copyright 2026 Naveen Pathak (Inside Silicon).
