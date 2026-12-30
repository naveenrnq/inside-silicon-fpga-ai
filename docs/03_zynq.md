# 03. Zynq explained: ARM cores and FPGA fabric on one chip

**Video:** episode 3. **Runs on:** reading only.

## What you will learn

- The two halves of a Zynq: the processing system (PS) and the programmable logic (PL).
- Zynq 7000 (PYNQ-Z2) and Zynq UltraScale+ (KV260, ZCU104).
- How a Zynq boots, and how the CPU and an accelerator share the work.

## 1. PS and PL

| Half | Contains | Used for |
|---|---|---|
| PS (processing system) | ARM cores, DDR controller, USB, Ethernet, SD, UART | Linux, Python, control |
| PL (programmable logic) | LUTs, flip-flops, DSP slices, block RAM | your accelerator |

They talk through AXI ports (episode 4) and share the board's DDR memory:
Linux on ARM → control registers over AXI → your accelerator in the PL → shared DDR → results back to Linux.

## 2. Zynq 7000: the PYNQ-Z2

| Part | Detail |
|---|---|
| Chip | XC7Z020-1CLG400C |
| CPU | dual Arm Cortex-A9 |
| Memory | 512 MB DDR3, 16-bit bus |
| Fabric | 85K logic cells, 220 DSP slices |
| Price | $129 (AMD University Program page) |

PS-PL ports (from the Zynq 7000 technical reference manual, UG585):

| Port | Count | Who leads | Use |
|---|---|---|---|
| M_AXI_GP | 2 | PS | control registers |
| S_AXI_GP | 2 | PL | light traffic |
| S_AXI_HP | 4 | PL | bulk data to DDR |
| S_AXI_ACP | 1 | PL | cache-coherent access |

Good for learning; limited by its narrow DDR3 and modest fabric. FINN no longer supports it officially.

## 3. Zynq UltraScale+

| Unit | What | Speed |
|---|---|---|
| APU | 4 × Cortex-A53 (2 on CG parts) | up to 1.5 GHz |
| RPU | 2 × Cortex-R5F (real-time) | up to 600 MHz |
| GPU | Mali-400 MP2 (EG and EV parts) | up to 667 MHz |
| VCU | H.264/H.265 video codec (EV only) | |

Three flavours: **CG** (2 × A53, no GPU), **EG** (4 × A53 + GPU), **EV** (EG + video codec).

PS-PL links (DS891): 6 HP/HPC slave ports (4 to DDR, 2 cache-coherent), 2 HPM master ports, ACP and ACE.

| Device | Logic cells | DSP | BRAM | URAM |
|---|---|---|---|---|
| ZU3EG | 154,350 | 360 | 7.6 Mb | 0 |
| ZU7EV (ZCU104) | 504,000 | 1,728 | 11.0 Mb | 27.0 Mb |
| K26 module (KV260) | 256K | about 1.2K | 144 blocks | 64 blocks |

## 4. How a Zynq boots

Boot ROM in the PS → first stage boot loader → (optional) load a bitstream → U-Boot → Linux. With PYNQ you can also load new bitstreams ("overlays") later while Linux keeps running.

## 5. Who does what

| Job | Where |
|---|---|
| Read the camera or a file | PS (Linux) |
| Resize, normalise | PS, or PL if it is the bottleneck |
| Network layers | PL accelerator |
| Pick the top result, act on it | PS |

One inference: the image goes into a DDR buffer → the PS writes "start" and the buffer address → the PL pulls the data over an HP port → computes → writes the result to DDR → the PS reads the answer. The PL can signal "done" with an interrupt instead of the CPU polling.

## Try it yourself

1. The PYNQ-Z2 DDR3 bus is 16 bits wide, so each transfer moves 2 bytes. Look up the DDR speed of your board (in million transfers per second) and work out its peak bandwidth: 2 bytes × transfers per second.
2. An MNIST image is 784 bytes at 8 bits per pixel. How many images per second could that bandwidth feed, ignoring all overhead? Real systems get well below this peak.

## Recap

- PS: ARM + DDR + peripherals. PL: your circuit.
- Zynq 7000: dual A9 (PYNQ-Z2). ZU+: 4 × A53, 2 × R5F, CG/EG/EV.
- Overlays load while Linux runs.

Next: [04_axi_dma.md](04_axi_dma.md)
