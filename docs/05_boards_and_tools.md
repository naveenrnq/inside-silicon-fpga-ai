# 05. Which FPGA board for AI, and which free tools

**Video:** episode 5. **Runs on:** reading only. Prices and support were checked on official pages in December 2026; check again before you buy, and check local distributors in your country.

## 1. The boards

| Board | Chip | Memory | Price (AMD list, USD) | PYNQ |
|---|---|---|---|---|
| PYNQ-Z2 | XC7Z020 (Zynq 7000), 2 × Cortex-A9 | 512 MB DDR3 | $129 | official 3.1 image |
| Kria KV260 | K26 module (Zynq UltraScale+), 256K logic cells, about 1.2K DSP | 4 GB DDR4 | $249 + $25 power supply | Kria-PYNQ install script |
| Kria KR260 | same K26 module; 4 × 1 GbE, SFP+ 10G, USB 3.0 | 4 GB DDR4 | $349 | Kria-PYNQ |
| ZCU104 | XCZU7EV, 504K logic cells, 1,728 DSP | 2 GB DDR4 (PS) | $1,678 | official 3.1 image |

Also worth knowing: **AUP-ZU3** (ZU3EG, 4 or 8 GB, PYNQ image, sold through Real Digital) and **Ultra96-V2** (ZU3EG, FINN supported).

## 2. Which tool supports which board (Dec 2026)

| Board | PYNQ | FINN full flow | DPU-PYNQ |
|---|---|---|---|
| PYNQ-Z2 | yes (3.1) | retired | no |
| KV260 / KR260 | yes (Kria-PYNQ) | yes | yes |
| ZCU104 | yes (3.1) | yes | yes |
| AUP-ZU3 | yes | yes | not listed |
| Ultra96-V2 | community | yes | yes |

hls4ml's VivadoAccelerator backend lists `pynq-z2`, `zcu102` and Alveo cards; other PYNQ boards work with some extra effort.

## 3. The free tools

Vivado licensing tiers from 2026.1 (AMD licensing page, node-locked):

| Tier | Price |
|---|---|
| BASIC | $0 (renewed yearly) |
| CORE | $1,200 |
| PRO | $2,400 |
| ENTERPRISE | $4,395 |
| GOLD | $10,000 |

The free **BASIC** tier covers all Zynq 7000 devices (PYNQ-Z2), all Kria modules (KV260, KR260) and Zynq UltraScale+ ZU1 to ZU7 (ZU3EG, ZU7EV). Vitis HLS C simulation and C synthesis need no licence at all.

Open source tools used in this series:

| Tool | Role | Needs |
|---|---|---|
| Brevitas | quantized training | PyTorch |
| QONNX | hand-off file format | Python |
| FINN | dataflow compiler | Linux, Docker, Vivado 2024.2 for bitfiles |
| hls4ml | network to HLS C++ | g++ to emulate, Vitis HLS to synthesise |
| PYNQ | Python on the board | a board image |

## 4. What your computer can do

| Runs on a plain computer | Needs the big AMD install |
|---|---|
| Brevitas training (CPU is fine) | bitstream builds (Vivado/Vitis, AMD account) |
| hls4ml emulation with g++ | FINN bitfiles: Linux or WSL2, Vivado/Vitis 2024.2 |
| FINN's Python front end and estimates | 8 to 16 GB of RAM for Zynq-sized parts |

## 5. Versions each tool asks for

| Tool | Version noted in its docs |
|---|---|
| PYNQ 3.1 overlays | built with Vivado 2024.1 |
| FINN | Vivado/Vitis 2024.2 |
| DPU-PYNQ | PYNQ 3.0 + Vitis AI 2.5 (repository archived Aug 2025) |

## 6. Recommendation

| You have or want | Good for |
|---|---|
| PYNQ-Z2 | learning PYNQ, AXI, hls4ml |
| KV260 | everything in this series |
| ZCU104 | bigger models, lab budgets |
| No board yet | episodes 1 to 13 need none |

Buying tips: use an authorised distributor (local warranty); the KV260 power supply is sold separately; plan for wired Ethernet. Students: look at the AMD University Program and ask your lab whether it has boards to borrow.

Next: [06_pynq_overlays.md](06_pynq_overlays.md)
