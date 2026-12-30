# Glossary

Short, plain explanations of every term used in the series, roughly in the order you meet them.

## Neural networks

- **MAC (multiply-accumulate):** `sum = sum + a × w`. Almost all the work in a neural network is MACs. Our MNIST network (784-64-64-10) needs 54,912 MACs per image.
- **Weight:** a number learned during training that multiplies an input.
- **Activation:** the output of a neuron after its activation function (here ReLU).
- **ReLU:** `max(0, x)`. Negative values become 0.
- **MNIST:** 70,000 images of handwritten digits (28 × 28 pixels = 784 inputs). Small and quick, so it is the "hello world" of FPGA AI.
- **Accuracy:** the fraction of test images classified correctly.
- **Latency:** the time for ONE input to go in and its answer to come out.
- **Throughput:** how many inputs are processed per second (always state the batch size).
- **Batch:** a group of inputs processed together.

## Numbers and quantization

- **Float32:** the normal 32-bit floating point number used for training.
- **Fixed point / integer:** a number stored as an integer times a fixed scale. Much cheaper in hardware.
- **Scale:** `real value = scale × integer`.
- **Quantization:** converting floats to a small number of integer levels (for example 8, 4 or 2 bits).
- **PTQ (post-training quantization):** train in float, round afterwards. Fine down to about 4 bits.
- **QAT (quantization-aware training):** train with rounding already in the forward pass, so the network learns to live with it. Needed at 3 bits and below.
- **Straight-through estimator (STE):** the trick that lets gradients flow through a rounding step during QAT.
- **Per-tensor / per-channel scale:** one scale for a whole layer, or one per output neuron.
- **Narrow range:** a signed range that leaves out the most negative value, for example −1, 0, +1 for 2 bits.
- **Truncate vs round:** truncation drops extra bits (always rounds down, which adds a bias); rounding goes to the nearest level.
- **Wrap vs saturate:** on overflow, wrap-around jumps to the other end of the range; saturation sticks at the largest value.
- **ap_fixed<W,I>:** the AMD/Xilinx HLS fixed point type: W bits in total, I of them before the binary point.

## Inside an FPGA

- **FPGA:** a chip whose circuit you define after manufacture, by loading a configuration (bitstream).
- **LUT (look-up table):** a tiny memory used as a logic gate; a 6-input LUT can implement any function of 6 inputs.
- **Flip-flop (FF):** stores one bit; updates on each clock edge. Used for pipelines and state.
- **DSP slice:** a hard multiplier plus wide adder. DSP48E2 (UltraScale+) does a 27 × 18 multiply and 48-bit add each clock.
- **Block RAM (BRAM):** on-chip memory blocks of 36 Kb (or two 18 Kb halves).
- **UltraRAM (URAM):** bigger on-chip blocks of 288 Kb, on UltraScale+ parts only.
- **Routing:** the programmable wires between blocks.
- **Bitstream (.bit):** the file that configures the FPGA.
- **Synthesis, place and route:** the tool steps that turn your design into a bitstream.
- **Timing / slack:** whether every signal arrives within one clock period. Negative slack means the design fails at that clock speed.
- **Logic cells:** AMD's marketing unit for the size of the fabric.

## Zynq and the board

- **Zynq:** an AMD chip with ARM processors and FPGA fabric on the same die.
- **PS (processing system):** the ARM side: CPUs, DDR controller, USB, Ethernet, SD.
- **PL (programmable logic):** the FPGA side.
- **Zynq 7000:** older family with dual Cortex-A9 (PYNQ-Z2 uses the XC7Z020).
- **Zynq UltraScale+ (ZU+):** newer family with quad Cortex-A53, dual Cortex-R5F; variants CG, EG (adds Mali GPU), EV (adds video codec).
- **Kria K26 / KV260:** a ZU+ system-on-module and its starter kit board.
- **DDR:** the board's main memory, outside the chip.
- **HP port:** a high-performance AXI port the PL uses to read and write DDR.

## Moving data

- **AXI:** the on-chip bus standard used between PS and PL.
- **VALID / READY handshake:** one transfer happens on a clock edge when both are high.
- **AXI-Lite:** simple, one word at a time; used for control registers.
- **AXI4 (full):** memory-mapped with bursts; used to read and write DDR.
- **AXI-Stream:** data flowing with no addresses; TDATA, TVALID, TREADY, TLAST.
- **DMA:** a block that copies between DDR and a stream without the CPU (MM2S: memory to stream, S2MM: stream to memory).
- **Contiguous buffer:** memory the DMA can use; in PYNQ you get it with `pynq.allocate`.

## Tools

- **Vivado:** AMD's FPGA design tool (block design, synthesis, place and route, bitstream). The BASIC tier is free and covers Zynq 7000, Kria and ZU1 to ZU7.
- **Vitis HLS:** turns C/C++ into hardware (RTL). C simulation and C synthesis need no licence.
- **HLS pragmas:** hints in the C++ (`PIPELINE`, `UNROLL`, `ARRAY_PARTITION`, `INTERFACE`).
- **II (initiation interval):** how many clock cycles between starting two iterations of a pipelined loop. II = 1 is the ideal.
- **PYNQ:** a Linux image plus Python library that loads bitstreams and talks to hardware from Python and Jupyter.
- **Overlay:** in PYNQ, a bitstream plus its `.hwh` file, used from Python.
- **.hwh (hardware handoff):** an XML file that tells PYNQ which IP blocks are in the design and their addresses.
- **Driver:** a Python class that wraps the registers of one IP block.
- **Brevitas:** a PyTorch library for quantization-aware training.
- **ONNX:** a standard file format for neural network graphs.
- **QONNX:** ONNX plus `Quant` nodes that can describe any bit width.
- **hls4ml:** converts a trained network into HLS C++; can emulate it bit-accurately on a CPU.
- **Reuse factor (hls4ml):** how many times each multiplier is reused per inference; higher means fewer multipliers and more cycles.
- **FINN:** AMD Research's compiler that builds one custom hardware block per layer (dataflow).
- **Streamlining (FINN):** folding scales and biases into integer thresholds.
- **MVAU (FINN):** matrix-vector-activation unit, the hardware block for one fully connected layer.
- **PE and SIMD (FINN):** PE = output neurons computed in parallel; SIMD = inputs per PE per clock. Cycles per layer ≈ (MH/PE) × (MW/SIMD).
- **Folding:** choosing PE and SIMD for each layer to trade area for speed.
- **Vitis AI:** AMD's flow for running large networks on the DPU.
- **DPU (DPUCZDX8G):** a soft 8-bit AI processor placed in the PL that runs compiled instructions.
- **.xmodel:** a network compiled for a specific DPU configuration.
- **xmutil:** a Kria command to load and unload accelerated applications.
- **JTAG:** a cable interface to program the FPGA directly from Vivado's Hardware Manager.
