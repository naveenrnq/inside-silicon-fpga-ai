"""EP11: hls4ml. Convert a PyTorch MNIST network to HLS C++, run the bit-accurate C++ emulation (g++ only, no AMD tools),
sweep the fixed point precision, and work out what reuse factor means for multiplier count."""
import os, shutil, numpy as np, torch, torch.nn as nn, hls4ml, time
from common import *
seed(0); style()
xtr, ytr, xte, yte = mnist()
Xtr = torch.tensor(xtr.reshape(-1, 784) / 255.0, dtype=torch.float32); Ytr = torch.tensor(ytr.astype(np.int64))
Xte = (xte.reshape(-1, 784) / 255.0).astype(np.float32)[:2000]; Yte = yte[:2000]
net = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))
opt = torch.optim.Adam(net.parameters(), 1e-3)
for ep in range(5):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 128):
        idx = perm[i:i + 128]; opt.zero_grad(); nn.functional.cross_entropy(net(Xtr[idx]), Ytr[idx]).backward(); opt.step()
net.eval()
with torch.no_grad(): fl = float((net(torch.tensor(Xte)).argmax(1).numpy() == Yte).mean())
work = os.path.join(ROOT, "build", "hls4ml"); os.makedirs(work, exist_ok=True)
rows = []
for prec in ["ap_fixed<16,6>", "ap_fixed<12,5>", "ap_fixed<10,4>", "ap_fixed<10,4,AP_RND,AP_SAT>", "ap_fixed<8,3>", "ap_fixed<8,3,AP_RND,AP_SAT>"]:
    cfg = hls4ml.utils.config_from_pytorch_model(net, (784,), granularity="model", default_precision=prec)
    od = os.path.join(work, prec.replace("<", "_").replace(">", "").replace(",", "_"))
    h = hls4ml.converters.convert_from_pytorch_model(net, hls_config=cfg, output_dir=od, backend="Vitis", part="xck26-sfvc784-2LV-c")
    t = time.time(); h.compile(); ct = time.time() - t
    y = h.predict(Xte); a = float((np.argmax(y, 1) == Yte).mean())
    rows.append({"precision": prec, "acc": a, "compile_s": ct}); print(rows[-1])
    if prec == "ap_fixed<16,6>":
        files = sorted(os.path.relpath(os.path.join(r, f), od) for r, _, fs in os.walk(od) for f in fs if f.endswith((".cpp", ".h", ".tcl")))
        top = open(os.path.join(od, "firmware", "myproject.cpp")).read()
layers = [(784, 64), (64, 64), (64, 10)]
rf = []
for R in [1, 2, 4, 8, 16, 32, 64]:
    rf.append({"reuse": R, "multipliers": sum(a * b // R for a, b in layers), "cycles_per_layer_approx": R})
put("e11.json", {"float_acc_2000": fl, "rows": rows, "files": files[:40], "top_cpp_head": top[:2500], "reuse": rf, "macs": sum(a * b for a, b in layers)})
fig, ax = plt.subplots(figsize=(13, 6.5))
ax.plot(range(len(rows)), [100 * r["acc"] for r in rows], "o-", ms=12, color=CY)
ax.axhline(100 * fl, ls="--", lw=2, color=AM, label=f"PyTorch float32: {100*fl:.1f} %")
for i, r in enumerate(rows): ax.annotate(f"{100*r['acc']:.1f}", (i, 100 * r["acc"]), textcoords="offset points", xytext=(0, 14), ha="center")
ax.set_xticks(range(len(rows))); ax.set_xticklabels([r["precision"].replace(",AP_RND,AP_SAT", "\nround+sat") for r in rows], fontsize=13); ax.set_ylim(0, 105)
ax.set_ylabel("accuracy on 2,000 test digits (%)"); ax.set_title("hls4ml bit-accurate emulation, same network, different fixed point types"); ax.legend(loc="lower left")
save(fig, "e11_precision.png")
shutil.rmtree(work, ignore_errors=True)
