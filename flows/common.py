"""Shared helpers for the Inside Silicon FPGA AI series demos.
Every number shown in a video comes from these scripts (results/*.json) or from a named public source."""
import os, json, gzip, struct, urllib.request
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.environ.get("FPGA_AI_FIGURES", os.path.join(ROOT, "figures"))
RESULTS = os.path.join(ROOT, "results")
DATA = os.environ.get("FPGA_AI_DATA", os.path.join(ROOT, "data"))
for d in (ASSETS, RESULTS, DATA): os.makedirs(d, exist_ok=True)

# chart colours (same dark theme as the videos)
BG = "#090e1c"; PANEL = "#0d1428"; FG = "#edf2ff"; DIM = "#8c9ebf"
CY = "#40d9ff"; AM = "#ffb833"; GR = "#59f28c"; MG = "#f2599a"; PU = "#9e80ff"; RD = "#ff5c54"
PAL = [CY, AM, GR, MG, PU, RD]

def style():
    plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": PANEL, "axes.edgecolor": DIM, "axes.labelcolor": FG,
        "xtick.color": FG, "ytick.color": FG, "text.color": FG, "font.size": 17, "axes.titlesize": 20,
        "axes.grid": True, "grid.color": "#26324d", "grid.alpha": 0.7, "legend.facecolor": PANEL, "legend.edgecolor": DIM,
        "savefig.facecolor": BG, "axes.prop_cycle": matplotlib.cycler(color=PAL), "lines.linewidth": 3})

def save(fig, name):
    p = os.path.join(ASSETS, name); fig.savefig(p, dpi=100, bbox_inches="tight"); plt.close(fig); print("asset", p); return p

def put(name, obj):
    p = os.path.join(RESULTS, name)
    json.dump(obj, open(p, "w"), indent=1, default=float); print("result", p); return obj

# MNIST from the PyTorch project's official mirror (the same one torchvision uses)
MIRROR = "https://ossci-datasets.s3.amazonaws.com/mnist/"
FILES = {"xtr": "train-images-idx3-ubyte.gz", "ytr": "train-labels-idx1-ubyte.gz",
         "xte": "t10k-images-idx3-ubyte.gz", "yte": "t10k-labels-idx1-ubyte.gz"}

def _read(fn):
    with gzip.open(fn, "rb") as f:
        magic = struct.unpack(">I", f.read(4))[0]
        if magic == 2051:
            n, r, c = struct.unpack(">III", f.read(12)); return np.frombuffer(f.read(), np.uint8).reshape(n, r, c)
        n = struct.unpack(">I", f.read(4))[0]; return np.frombuffer(f.read(), np.uint8)

def mnist():
    out = {}
    for k, fn in FILES.items():
        p = os.path.join(DATA, fn)
        if not os.path.exists(p): urllib.request.urlretrieve(MIRROR + fn, p)
        out[k] = _read(p)
    return out["xtr"], out["ytr"], out["xte"], out["yte"]

def seed(s=0):
    import random; random.seed(s); np.random.seed(s)
    try:
        import torch; torch.manual_seed(s); torch.use_deterministic_algorithms(False)
    except ImportError: pass
