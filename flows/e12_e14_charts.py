"""Charts for EP12 (folding) and EP14 (FINN estimates on the KV260)."""
import json, numpy as np
from common import *
style()
d12 = json.load(open(os.path.join(RESULTS, "e12.json")))
fig, ax = plt.subplots(figsize=(14, 6.5))
names = ["layer 1 (784 to 64)", "layer 2 (64 to 64)", "layer 3 (64 to 10)"]
x = np.arange(3); w = 0.2
for i, f in enumerate(d12["fold"]):
    ax.bar(x + (i - 1.5) * w, f["cycles"], w, label=f"{f['name']}: {f['bottleneck']:,} cycles/image", color=PAL[i])
ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(names); ax.set_ylabel("cycles per image (log scale)")
ax.set_title("Folding: cycles = (MH / PE) x (MW / SIMD). The slowest layer sets the pace."); ax.legend(fontsize=13)
save(fig, "e12_folding.png")
d14 = json.load(open(os.path.join(RESULTS, "e14.json")))
fig, axs = plt.subplots(1, 2, figsize=(16, 6.5))
for tag, c, lab in [("in8", RD, "8-bit input pixels"), ("in2", GR, "2-bit input pixels")]:
    fps = [10000, 100000, 1000000]
    br = [d14[f"{tag}_{f}"]["reports"]["estimate_layer_resources.json"]["total"]["BRAM_18K"] for f in fps]
    lut = [d14[f"{tag}_{f}"]["reports"]["estimate_layer_resources.json"]["total"]["LUT"] for f in fps]
    axs[0].plot(range(3), br, "o-", color=c, label=lab, ms=10); axs[1].plot(range(3), lut, "o-", color=c, label=lab, ms=10)
axs[0].axhline(288, color=AM, ls="--", lw=2, label="K26 block RAM: 144 x 36 Kb = 288 x 18 Kb")
for a, t in zip(axs, ["Block RAM (18 Kb units)", "LUTs"]):
    a.set_xticks(range(3)); a.set_xticklabels(["10 k", "100 k", "1 M"]); a.set_xlabel("target images per second"); a.set_title(t); a.legend(fontsize=12)
axs[1].set_yscale("log")
fig.suptitle("FINN estimate reports for the KV260 (xck26), same 2-bit network", color=FG, fontsize=20)
save(fig, "e14_finn_estimates.png")
