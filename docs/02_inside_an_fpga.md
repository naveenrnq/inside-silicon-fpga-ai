# 02. Inside an FPGA: LUTs, flip-flops, DSP slices and block RAM

**Video:** episode 2. **Runs on:** reading only.

## What you will learn

- How a look-up table (LUT) implements logic.
- What flip-flops, routing, DSP slices, block RAM and UltraRAM do.
- How to check whether a network fits on a chip.

## 1. Look-up tables

A LUT is a tiny memory. Its inputs are used as the address, and its contents are the truth table, set when the FPGA is configured. A 6-input LUT can implement any function of 6 inputs. For example, a 2-bit × 2-bit multiply is just a small truth table:

| a | b | a × b |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 3 | 6 |
| 3 | 3 | 9 |

This is why very low bit widths are so cheap on an FPGA: a 2-bit multiply needs only a few LUTs.

## 2. Flip-flops

A flip-flop stores one bit and updates on every clock edge. Putting registers between stages makes a **pipeline**: multiply → register → add → register → activation → register. Each stage works on a different input at the same time.

| Family | Group | LUTs | Flip-flops |
|---|---|---|---|
| 7 series (Zynq 7000) | slice | 4 | 8 |
| UltraScale+ | CLB | 8 | 16 |

## 3. Routing and the bitstream

Programmable wires (short, medium and long) and switches connect everything. Long routes limit the clock speed. The tool flow is: your design (HDL, HLS or a compiler) → synthesis → place and route → bitstream (`.bit`) → load into the FPGA.

## 4. DSP slices

| Family | Block | Multiplier | Accumulator |
|---|---|---|---|
| 7 series | DSP48E1 | 25 × 18 bits | 48 bits |
| UltraScale+ | DSP48E2 | 27 × 18 bits | 48 bits |

One DSP does one MAC per clock, wide enough for 8- or 16-bit maths. AMD documents a method to pack two INT8 multiplies into one DSP48E2.

## 5. On-chip memory, small to large

- Flip-flops: single bits, every cycle.
- Distributed RAM: LUTs used as memory.
- Block RAM: 36 Kb blocks (or two 18 Kb), two ports, one access per port per clock. Used for weights, buffers and FIFOs.
- UltraRAM: 288 Kb blocks (UltraScale+ only).
- External DDR: huge, but slow and expensive per access.

## 6. Three real chips

| Chip | Logic cells | DSP slices | Block RAM | UltraRAM |
|---|---|---|---|---|
| XC7Z020 (PYNQ-Z2) | 85K | 220 | 630 KB | none |
| ZU3EG | 154K | 360 | 7.6 Mb | none |
| K26 (KV260) | 256K | about 1.2K | 144 blocks | 64 blocks |

## 7. Worked example: does it fit?

Our MNIST network has 55,050 weights.

- At 2 bits: 55,050 × 2 = 110,100 bits ≈ 13.4 KB. Fits easily in block RAM on any of these chips.
- At 8 bits: ≈ 54 KB. Still fits.
- A ResNet-50 (about 25 million weights) at 8 bits is about 25 MB: far too big for on-chip memory, so its weights must live in DDR. This is why there are two styles of FPGA AI: a custom pipeline with weights on chip (FINN, small networks) and a general engine with weights in DDR (the DPU, big networks).

## 8. Leave headroom

Datasheet numbers are maximums. Routing and timing get hard as a chip fills up, so plan to use well below 100 %.

## Try it yourself

1. How many 36 Kb block RAMs does the 2-bit MNIST network need, if perfectly packed? (110,100 / 36,864 ≈ 3.)
2. If a design needs 784 multipliers at 8 bits and each takes one DSP, which of the three chips can hold it? (Only the K26 with about 1.2K DSPs, and then only just.)

## Recap

- LUT: a 6-input truth table.
- Flip-flops: pipelines and state.
- DSP: one MAC per clock.
- BRAM 36 Kb, URAM 288 Kb.
- Count the bits before you build.

Next: [03_zynq.md](03_zynq.md)
