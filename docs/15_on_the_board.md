# 15. Programming the board: from a blank SD card to neural network inference

**Video:** episode 15. **Runs on:** a PYNQ-Z2 or a Kria KV260. Steps from the PYNQ docs, the Kria-PYNQ README, the Kria docs, the FINN docs and the DPU-PYNQ README. Board numbers shown in the video are published results, labelled; we did not use a board ourselves.

Keep this page open next to your board.

## 1. What you need

| Item | Note |
|---|---|
| Board + power supply | the KV260 supply is sold separately |
| microSD card | 16 GB or more for KV260 Ubuntu 22.04 |
| Ethernet cable | to your PC or router |
| Micro-USB cable | serial console (UART) |
| SD card imaging tool | e.g. balenaEtcher or Raspberry Pi Imager |

## 2. Part 1: PYNQ-Z2

### Prepare the card

1. Download the PYNQ-Z2 image from the PYNQ website (pynq.io, Boards section). PYNQ 3.1 is the latest.
2. Write the image to the microSD card with your imaging tool. **Writing an image erases everything on the card. Check the drive letter twice.**
3. Eject the card safely.

### Boot (six steps from the PYNQ docs)

1. Boot jumper to **SD**.
2. Power jumper to **USB** (or REG if you use a power supply).
3. Insert the card in the slot underneath.
4. Micro-USB cable into the **PROG UART** port.
5. Ethernet cable.
6. Power on. The Done LED lights after a few seconds; about a minute later the LEDs flash and then the blue LEDs go off: ready.

### Connect

- **Direct cable:** give your PC a static address, for example 192.168.2.1 with mask 255.255.255.0, then open http://192.168.2.99 in your browser.
- **Through your router:** open http://<board IP address> (find it in your router's device list, or use the hostname `pynq`).
- Log in with **xilinx / xilinx**. You will see the getting started notebooks, running on the board.

## 3. Part 2: Kria KV260

The KV260 does not use a PYNQ image. You start from the official Ubuntu image for Kria, then install PYNQ on top.

Order: write the Ubuntu image for Kria to the card → check the boot firmware → boot and log in → install Kria-PYNQ → open JupyterLab.

### Boot firmware warning

Both the Kria docs and the Kria-PYNQ README warn that Ubuntu 22.04 may not boot if the boot firmware stored on the module does not match. They recommend updating the module's boot firmware to the **2022.1** version (the Kria Wiki has the file and steps). The firmware lives in the module's QSPI flash, so it stays when you change SD cards.

### First boot over the serial console

Connect the micro-USB cable and open a serial terminal (PuTTY, Tera Term, `screen` or `minicom`):

```
115200 baud, 8 data bits, no parity, 1 stop bit
```

```bash
# log in as: ubuntu   (you must set a new password the first time)
ip addr                 # note the board's IP address
ping -c 3 github.com    # check the internet works
```

### Install PYNQ (Kria-PYNQ README)

```bash
git clone https://github.com/Xilinx/Kria-PYNQ.git
cd Kria-PYNQ/
sudo bash install.sh -b KV260
```

It takes about 25 minutes. Then open **http://<board-ip>:9090/lab** in your browser (password: **xilinx**).

Optional self test:

```bash
cd Kria-PYNQ
sudo ./selftest.sh      # the KV260 test_apps part needs a monitor and a USB webcam
```

## 4. Copying your files

Whatever tool made them, you copy the same kinds of files: a `.bit`, a `.hwh` with the same base name, a Python driver or notebook, and your test data. Three ways:

- Drag them into Jupyter's file browser and press **Upload**.
- `scp` from your computer:

```bash
# PYNQ-Z2 image (user xilinx)
scp design.bit design.hwh xilinx@192.168.2.99:~/
# KV260 Ubuntu (user ubuntu)
scp deploy-on-pynq.zip ubuntu@<board-ip>:~/
ssh ubuntu@<board-ip> 'unzip deploy-on-pynq.zip -d mydesign'
```

- On the PYNQ-Z2 image, the board also shares its home folder over the network (Samba) at `\\192.168.2.99\xilinx`.

## 5. Four ways to run a network

### Way 1: your own overlay (PYNQ)

```python
from pynq import Overlay, allocate
overlay = Overlay('/home/xilinx/design.bit')   # design.hwh next to it
# then registers for control, DMA buffers for data (see 04_axi_dma.md)
```

### Way 2: a FINN deploy package

```bash
unzip deploy-on-pynq.zip -d finn-demo
cd finn-demo/driver
sudo python3 validate.py ...        # your validation script
sudo python3 driver.py --exec_mode throughput_test \
     --bitfile ../bitfile/finn-accel.bit --batchsize 1000
cat nw_metrics.txt
```

### Way 3: the DPU (DPU-PYNQ)

```bash
pip3 install pynq-dpu --no-build-isolation
cd $PYNQ_JUPYTER_NOTEBOOKS
pynq get-notebooks pynq-dpu -p .
```

```python
from pynq_dpu import DpuOverlay
overlay = DpuOverlay("dpu.bit")
overlay.load_model("dpu_mnist_classifier.xmodel")
```

### Way 4: hls4ml VivadoAccelerator

```python
from axi_stream_driver import NeuralNetworkOverlay
nn = NeuralNetworkOverlay('hls4ml_nn.bit', X.shape, y_shape)
y_hw, latency, throughput = nn.predict(X, profile=True)
```

## 6. Without PYNQ

**JTAG with Vivado:** connect the USB cable, open the Hardware Manager → Open target → Auto connect → Program Device → select the `.bit` → Program. Useful for testing a bitstream without Linux, but it is lost when the board powers off.

**Kria's xmutil** (Kria docs) loads accelerated applications on Ubuntu:

```bash
sudo xmutil listapps
sudo xmutil unloadapp
sudo xmutil loadapp <app-name>
```

## 7. Troubleshooting

| Symptom | Check |
|---|---|
| PYNQ-Z2: no Done LED | boot jumper on SD; write the card again |
| KV260: Ubuntu doesn't boot | boot firmware version (2022.1 recommended) |
| Board not found on the network | serial console, then `ip addr` |
| Jupyter won't open | right address and port: KV260 uses `:9090/lab` |
| Overlay fails to load | `.hwh` next to the `.bit`, same name, same build |
| DMA hangs | buffer size, transfer length limit, TLAST |
| Wrong results | input scaling and data type |
| DPU model fails | the `.xmodel` version matches the overlay |

## 8. Good habits

```bash
# before unplugging the board, always:
sudo shutdown -h now
```

Pulling the power can corrupt the SD card.

Debug in small steps: the board's own examples, unchanged → the simplest overlay → your accelerator with one input → a full batch → measure ([16_measuring.md](16_measuring.md)).

## Recap

- PYNQ-Z2: image, jumpers, 192.168.2.99, xilinx/xilinx.
- KV260: Ubuntu, 2022.1 firmware, Kria-PYNQ, :9090/lab.
- Copy `.bit` + `.hwh` + driver; run with an Overlay, FINN, the DPU or hls4ml.
- JTAG and xmutil as alternatives.
