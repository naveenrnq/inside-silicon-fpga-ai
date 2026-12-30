# 06. PYNQ explained: load FPGA hardware from Python with overlays

**Video:** episode 6. **Runs on:** reading; the code runs on a PYNQ board (see [15_on_the_board.md](15_on_the_board.md) for setting one up).

## The whole idea in three lines

```python
from pynq import Overlay
overlay = Overlay('/home/xilinx/tutorial_1.bit')
overlay.scalar_add.register_map
```

## 1. What PYNQ is

- A **board image**: Linux + Python + Jupyter.
- The **pynq library**: loads bitstreams and talks to IP blocks.
- **Overlays**: hardware libraries you use from Python.

PYNQ 3.1 (from its changelog): official images for PYNQ-Z1, PYNQ-Z2 and ZCU104; overlays built with Vivado 2024.1; new PYNQ.remote, PYNQ.cpp and a Docker image build. Kria boards use the separate Kria-PYNQ install script.

## 2. Board setup (PYNQ-Z2)

LEDs: red = power, Done = bitstream loaded, after about a minute the LEDs flash, then the blue LEDs go off = ready.

| Connection | Open in your browser |
|---|---|
| Direct cable, static IP on your PC (e.g. 192.168.2.1) | http://192.168.2.99 |
| Through a router | http://<board IP address> |
| Hostname | pynq |
| Login | xilinx / xilinx |

## 3. What an overlay is

| File | What it is | Who reads it |
|---|---|---|
| design.bit | the bitstream | the FPGA |
| design.hwh | hardware handoff (XML) | the pynq library |
| design.py (optional) | a custom Python class | you |

From the `.hwh` PYNQ learns the IP block names and types, where each block lives in memory, and the register names and bit fields. **The `.bit` and `.hwh` must have the same base name and come from the same build.**

## 4. From Vivado to the board, step by step

1. Block design: Zynq PS + your IP.
2. Connect with AXI (Lite for control, DMA for data).
3. Assign addresses in the address editor.
4. Run synthesis and implementation, then generate the bitstream.
5. Collect the two files (typical locations):
   - `.bit`: `<project>.runs/impl_1/<top>.bit`
   - `.hwh`: `<project>.gen/sources_1/bd/<bd>/hw_handoff/<bd>.hwh`
   Rename them to `design.bit` and `design.hwh`.
6. Copy both to the board (Jupyter upload, or `scp design.bit design.hwh xilinx@192.168.2.99:~/`).
7. Load and explore:

```python
from pynq import Overlay
overlay = Overlay('/home/xilinx/design.bit')
overlay?                # lists the IP blocks found
add_ip = overlay.scalar_add
add_ip.register_map     # named registers from the .hwh
```

## 5. Talking to hardware: a custom driver

Following the PYNQ overlay tutorial, a driver for an HLS "add" block:

```python
from pynq import DefaultIP

class AddDriver(DefaultIP):
    bindto = ['xilinx.com:hls:add:1.0']     # the IP's VLNV from the .hwh
    def __init__(self, description):
        super().__init__(description=description)
    def add(self, a, b):
        self.write(0x10, a)
        self.write(0x18, b)
        return self.read(0x20)
```

Define the class **before** you create the `Overlay`, and PYNQ binds it automatically: `overlay.scalar_add.add(4, 5)`.

A neural network overlay follows the same pattern: `Overlay('net.bit')` → `allocate` input and output buffers → copy a batch of images in → start DMA send and receive → wait → read the results.

Rule: **registers for control, DMA for data.** One register write is one AXI-Lite transfer, and the Python overhead is far bigger than the transfer itself.

## 6. Beyond the notebook

```bash
ssh xilinx@192.168.2.99
sudo python3 my_inference.py      # same pynq library, no notebook
```

## Four words to keep straight

| Word | Meaning |
|---|---|
| Bitstream (.bit) | configures the fabric |
| Hardware handoff (.hwh) | what's inside, for PYNQ |
| Overlay | .bit + .hwh, used from Python |
| Driver | Python class for one IP block |

Next: [07_fixed_point.md](07_fixed_point.md), where we start running code.
