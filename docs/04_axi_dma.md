# 04. AXI, AXI-Stream and DMA: how the CPU talks to your accelerator

**Video:** episode 4. **Runs on:** reading (the code runs on a PYNQ board).

## What you will learn

- The VALID/READY handshake behind every AXI transfer.
- AXI-Lite for control, AXI4 for memory, AXI-Stream for data in motion.
- How a DMA moves data, and the three classic DMA mistakes.

## 1. The handshake

On every clock edge:

| VALID | READY | Result |
|---|---|---|
| 0 | 0 | nothing |
| 1 | 0 | sender waits (back pressure) |
| 0 | 1 | receiver waits |
| 1 | 1 | one transfer |

## 2. AXI-Lite: control registers

One word per access, no bursts, each register has an address offset. Used for start, status and settings. In PYNQ:

```python
from pynq import MMIO
ip = MMIO(0x40000000, 0x1000)   # base address, size of the register space
ip.write(0x10, 4)               # register at offset 0x10
ip.write(0x18, 5)
result = ip.read(0x20)
```

## 3. AXI4: memory with bursts

Send the address once, then up to 256 data beats. Five channels: write address (AW), write data (W), write response (B), read address (AR), read data (R). Used by an accelerator to read weights or images from DDR.

## 4. AXI-Stream: data in motion

| Signal | Meaning |
|---|---|
| TDATA | the data word |
| TVALID | sender has data |
| TREADY | receiver can take it |
| TLAST | last word of a packet |
| TKEEP | which bytes are valid (optional) |

No addresses. Ideal for joining layers: input stream → layer 1 → layer 2 → layer 3 → output stream.

## 5. DMA

The AXI DMA (AMD PG021) copies DDR → stream (MM2S) and stream → DDR (S2MM) without the CPU. A round trip from the PYNQ documentation:

```python
from pynq import allocate
import numpy as np

dma = overlay.const_multiply.multiply_dma     # name depends on your design
in_buffer  = allocate(shape=(5,), dtype=np.uint32)
out_buffer = allocate(shape=(5,), dtype=np.uint32)
in_buffer[:] = np.arange(5)

dma.sendchannel.transfer(in_buffer)
dma.recvchannel.transfer(out_buffer)
dma.sendchannel.wait()
dma.recvchannel.wait()
print(out_buffer)
```

Starting one channel by hand (simple mode): set RUN in the control register → write the buffer's physical address → write the length in bytes (this starts it) → poll status or wait for the interrupt.

### Three DMA gotchas

| Gotcha | Fix |
|---|---|
| Buffer not contiguous | always use `pynq.allocate` |
| Caches | flush before send, invalidate after receive (PYNQ does this for you) |
| Maximum length | a build-time setting of the DMA IP; set it large enough |

### Why `wait()` hangs

- The accelerator never asserts **TLAST**, so the receive side never finishes.
- The length is too short, so the transfer stops early.
- The buffer size does not match what the hardware produces.

## 6. Which AXI for what

| Interface | Traffic | Has addresses | Typical use |
|---|---|---|---|
| AXI-Lite | tiny, occasional | yes | start, done, settings, small results |
| AXI4 master | bulk bursts | yes | accelerator reads weights/images from DDR |
| AXI-Stream (+ DMA) | continuous | no | pixels and activations flowing through layers |

## 7. Worked example: why batching matters

The hardware might handle one MNIST image in under a microsecond, but each Python call to start a DMA costs many microseconds. Send one DMA for a whole batch of images instead of one per image.

## Wiring it in Vivado (for later)

Zynq PS block → add the AXI DMA and your accelerator → run connection automation → address editor (base addresses) → generate bitstream and collect the `.hwh` file.

## Recap

- VALID and READY on every channel.
- AXI-Lite: registers. AXI4: bursts to DDR. AXI-Stream: pipelines.
- DMA: memory to stream and back; use `pynq.allocate`.

Next: [05_boards_and_tools.md](05_boards_and_tools.md)
