# 00. Getting started (for complete beginners)

This page takes you from a fresh computer to running your first script from the series. Take it slowly; every step says what you should see.

## What you need

- A computer with Windows 10/11, macOS or Linux, and about 5 GB of free disk space.
- An internet connection (the scripts download the MNIST digits dataset, about 12 MB, the first time).
- No FPGA board and no AMD software for episodes 1 to 13.

### A note for Windows users

Most of this works on plain Windows. Two things need Linux tools:

- the C++ simulations in episodes 10 and 11 need `g++`;
- FINN (episodes 12 and 14) only runs on Linux.

The easiest way to get both is **WSL2** (Windows Subsystem for Linux). Open PowerShell as administrator and run:

```powershell
wsl --install -d Ubuntu-24.04
```

Restart when asked, open "Ubuntu" from the Start menu, pick a user name and password, and then follow the **Linux** instructions below inside that Ubuntu window. Everything in this repository was tested on Ubuntu 24.04.

## Step 1. Install Python, Git and a C++ compiler

**Linux or WSL (Ubuntu):**

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git g++
python3 --version     # should print Python 3.10 or newer
g++ --version         # should print g++ 11 or newer
```

**macOS:** install the command line tools (this gives you Git and a C++ compiler), then Python from python.org or Homebrew.

```bash
xcode-select --install
python3 --version
```

**Windows without WSL:** install Python 3.12 or newer from python.org (tick "Add python.exe to PATH" in the installer) and Git from git-scm.com. You can then run episodes 7, 8, 9 and 16; use WSL for the rest.

## Step 2. Download this repository

```bash
cd ~                                  # your home folder
git clone <this repository's URL>
cd inside-silicon-fpga-ai
ls                                    # you should see README.md, flows, hls, docs ...
```

The URL is shown on the repository's GitHub page under the green **Code** button.

## Step 3. Make a virtual environment

A virtual environment is a private folder of Python packages for this project, so nothing clashes with other projects.

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows (no WSL): .venv\Scripts\activate
```

Your prompt now starts with `(.venv)`. Do this `activate` step again every time you open a new terminal.

## Step 4. Install the packages

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs PyTorch (CPU version), Brevitas, QONNX, hls4ml and a few helpers. It takes a few minutes and about 2 GB. If PyTorch is slow to install, you can install the CPU-only build first with:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

and then run `pip install -r requirements.txt` again.

Check it worked:

```bash
python -c "import torch, brevitas, qonnx, hls4ml; print('all good')"
```

## Step 5. Run your first script

```bash
python flows/e07_fixed_point.py
```

The first time, it downloads MNIST into the `data/` folder. Then it trains a small network for 5 short passes over the data and tests it at 16, 8, 6, 5, 4, 3 and 2 bits. It takes about one minute on a laptop. At the end it prints lines starting with `result` and `asset`: the numbers are saved in `results/e07.json` and the charts in `figures/`.

You should see accuracies close to ours:

| Bits | Our accuracy |
|---|---|
| float32 | 96.6 % |
| 8 | 96.5 % |
| 4 | 96.1 % |
| 3 | 90.8 % |
| 2 | 8.9 % |

Your numbers can differ slightly (by a few tenths of a percent) because training on different CPUs is not bit-for-bit identical. The big drop at 2 bits will always be there; that is the whole point of episode 7.

## If something goes wrong

| Problem | Fix |
|---|---|
| `python3: command not found` | Python is not installed or not on your PATH. Repeat step 1. |
| `No module named torch` | You forgot `source .venv/bin/activate`, or step 4 failed. |
| Download of MNIST fails | Check your internet connection or proxy, then run the script again; it continues from where it stopped. |
| `g++: command not found` | Install it (step 1). On Windows use WSL. |
| Very slow training | Normal on old laptops. Close other programs; it still finishes. |

## Where to go next

Read [glossary.md](glossary.md) once, then start with [01_why_fpga.md](01_why_fpga.md), or jump straight to [07_fixed_point.md](07_fixed_point.md) if you want to run code now.
