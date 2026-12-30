"""EP16: how to measure honestly, shown on a CPU baseline (our cloud CPU, not an FPGA board).
Same float MNIST MLP, batch 1 vs batch 1000, with warm-up and repeated runs; report the median."""
import time, statistics, numpy as np, torch, torch.nn as nn, platform, os
from common import *
seed(0); torch.set_num_threads(1)
xtr, ytr, xte, yte = mnist()
X = torch.tensor(xte.reshape(-1, 784) / 255.0, dtype=torch.float32)
net = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10)).eval()
def bench(batch, reps=7, n_img=10000):
    times = []
    with torch.no_grad():
        for _ in range(2): net(X[:batch])                     # warm-up
        for _ in range(reps):
            t = time.perf_counter()
            for i in range(0, n_img, batch): net(X[i:i + batch])
            times.append(time.perf_counter() - t)
    med = statistics.median(times)
    return {"batch": batch, "median_s_10k": med, "images_per_s": n_img / med, "min_s": min(times), "max_s": max(times)}
rows = [bench(1), bench(10), bench(100), bench(1000)]
for r in rows: print(r)
put("e16.json", {"cpu": platform.processor() or platform.machine(), "threads": 1, "rows": rows})
style()
fig, ax = plt.subplots(figsize=(13, 6.5))
b = [r["batch"] for r in rows]; v = [r["images_per_s"] for r in rows]
ax.bar([str(x) for x in b], v, color=CY)
for i, x in enumerate(v): ax.text(i, x * 1.03, f"{x:,.0f}", ha="center")
ax.set_xlabel("batch size"); ax.set_ylabel("images per second"); ax.set_title("Same float MNIST network, one Xeon core in the cloud, median of 7 runs")
save(fig, "e16_cpu_batch.png")
