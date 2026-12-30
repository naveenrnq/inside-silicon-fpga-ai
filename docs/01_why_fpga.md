# 01. Why run AI on an FPGA? CPU vs GPU vs FPGA vs ASIC

**Video:** episode 1. **Runs on:** reading only.

## What you will learn

- The three numbers that matter for any AI chip: throughput, energy and latency.
- How CPUs, GPUs, FPGAs and ASICs differ.
- Why moving data costs more energy than doing the maths.
- When an FPGA is a good choice, and when it is not.

## 1. What a neural network needs

A neural network is mostly multiply-accumulate (MAC) operations. Ask three questions of any chip:

| Question | Measured as |
|---|---|
| Throughput | MACs, or images, per second |
| Energy | joules per image |
| Latency | time for ONE answer |

## 2. Four kinds of chips

| Chip | Strength | Weakness |
|---|---|---|
| CPU | flexible, easy to program | few MACs per clock |
| GPU | huge throughput on batches | power hungry, wants big batches |
| FPGA | custom circuit, low latency | harder to program |
| ASIC | best efficiency | fixed forever, costly to make |

An FPGA gives you logic (look-up tables and flip-flops), hard multipliers (DSP slices) and small RAMs spread across the chip. You wire them into the exact circuit your network needs.

## 3. Where the energy goes

Energy per operation in a 45 nm chip (Horowitz, ISSCC 2014, as reproduced by Han et al. 2015):

| Operation | Energy |
|---|---|
| 8-bit integer add | 0.03 pJ |
| 8-bit integer multiply | 0.2 pJ |
| 32-bit float multiply | 3.7 pJ |
| 32-bit read from an 8 KB SRAM | about 5 pJ |
| 32-bit read from DRAM | about 640 pJ |

Two lessons: small integers are far cheaper than floats, and fetching a number from DRAM costs over 100 times more than multiplying it. An FPGA lets you use **small numbers** (8, 4, even 2 bits), keep **weights on chip**, and build **your own pipeline** where data flows from layer to layer.

## 4. When an FPGA wins, and when it doesn't

| Good fit | Poor fit |
|---|---|
| Batch of one, low and predictable latency | Training (GPUs are far easier) |
| Edge devices with a few watts | Huge models that need big memory bandwidth |
| Odd number formats (2-bit, 3-bit, custom) | Fast iteration (hardware builds are slow) |

A typical edge system on one Zynq chip: a camera or sensor feeds the FPGA fabric (pre-processing plus the network), the ARM cores run Linux and control, and you get an action within milliseconds.

## 5. Common questions

- **Is an FPGA faster than a GPU?** For big-batch throughput, usually not. For single-input latency and energy at the edge, often yes.
- **Do I need Verilog?** Not for this series. FINN, hls4ml and Vitis AI generate the hardware. Knowing about clocks, registers and memories (episodes 2 to 4) helps a lot.

## Try it yourself

1. Our network needs 54,912 MACs per image. At 0.2 pJ per 8-bit multiply, what is the energy for the multiplies alone? (About 11 nJ.)
2. If every weight (55,050 of them) had to come from DRAM at 640 pJ per read, what would that cost per image? (About 35 µJ, over 3,000 times more.) That is why keeping weights on chip matters.

## Recap

- Networks are mostly MACs.
- Data movement costs the most energy.
- FPGAs give you custom circuits and tiny number formats.
- They shine at batch-1 latency and at the edge; GPUs still win at training.

Next: [02_inside_an_fpga.md](02_inside_an_fpga.md)
