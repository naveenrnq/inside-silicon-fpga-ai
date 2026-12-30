"""EP7: neural network math in fixed point.
1) count MACs of a small MLP, 2) train it in float on MNIST, 3) round its weights and activations to n-bit
integers after training (post-training quantization), measure accuracy, 4) show one dot product in int8."""
import numpy as np, torch, torch.nn as nn
from common import *
seed(0); style()
xtr, ytr, xte, yte = mnist()
Xtr = torch.tensor(xtr.reshape(-1, 784) / 255.0, dtype=torch.float32); Ytr = torch.tensor(ytr.astype(np.int64))
Xte = torch.tensor(xte.reshape(-1, 784) / 255.0, dtype=torch.float32); Yte = torch.tensor(yte.astype(np.int64))
net = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))
opt = torch.optim.Adam(net.parameters(), 1e-3)
for ep in range(5):
    perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 128):
        idx = perm[i:i + 128]; opt.zero_grad(); nn.functional.cross_entropy(net(Xtr[idx]), Ytr[idx]).backward(); opt.step()
net.eval()
def acc(f): 
    with torch.no_grad(): return float((f(Xte).argmax(1) == Yte).float().mean())
float_acc = acc(net)
macs = [784 * 64, 64 * 64, 64 * 10]; params = sum(p.numel() for p in net.parameters())

def qsym(t, bits):          # symmetric per-tensor uniform quantizer, returns dequantized values
    if bits >= 32: return t
    qmax = 2 ** (bits - 1) - 1; s = t.abs().max() / qmax
    return torch.clamp(torch.round(t / s), -qmax, qmax) * s
def qact(t, bits, maxv):    # unsigned activation quantizer after ReLU
    if bits >= 32: return t
    qmax = 2 ** bits - 1; s = maxv / qmax
    return torch.clamp(torch.round(t / s), 0, qmax) * s
with torch.no_grad():
    amax = []; h = Xtr[:2000]
    for l in net:
        h = l(h)
        if isinstance(l, nn.ReLU): amax.append(float(h.max()))
rows = []
for b in [16, 8, 6, 5, 4, 3, 2]:
    W = [qsym(l.weight.data, b) for l in net if isinstance(l, nn.Linear)]
    B = [l.bias.data for l in net if isinstance(l, nn.Linear)]
    def f(x, b=b, W=W, B=B):
        h = x
        for k in range(3):
            h = h @ W[k].T + B[k]
            if k < 2: h = qact(torch.relu(h), b, amax[k])
        return h
    rows.append({"bits": b, "acc": acc(f)})
    print(b, rows[-1]["acc"])
# one dot product: 4 inputs, int8
rng = np.random.default_rng(3); a = rng.uniform(0, 1, 4).round(3); w = rng.uniform(-1, 1, 4).round(3)
sa, sw = 1 / 127, 1 / 127
qa, qw = np.round(a / sa).astype(int), np.round(w / sw).astype(int)
acc_int = int((qa * qw).sum()); approx = acc_int * sa * sw; exact = float((a * w).sum())
res = put("e07.json", {"float_acc": float_acc, "macs": macs, "total_macs": sum(macs), "params": params, "ptq": rows,
    "dot": {"a": a.tolist(), "w": w.tolist(), "qa": qa.tolist(), "qw": qw.tolist(), "int_sum": acc_int, "approx": approx, "exact": exact}})
fig, ax = plt.subplots(figsize=(13, 6.5))
bits = [r["bits"] for r in rows]; accs = [100 * r["acc"] for r in rows]
ax.plot(range(len(bits)), accs, "o-", color=CY, ms=12); ax.axhline(100 * float_acc, color=AM, ls="--", lw=2, label=f"float32: {100*float_acc:.2f} %")
for i, v in enumerate(accs): ax.annotate(f"{v:.1f}", (i, v), textcoords="offset points", xytext=(0, 14), ha="center", color=FG)
ax.set_xticks(range(len(bits))); ax.set_xticklabels([f"{b}-bit" for b in bits]); ax.set_ylabel("MNIST test accuracy (%)")
ax.set_title("Same trained network, weights and activations rounded after training"); ax.legend(loc="lower left"); ax.set_ylim(0, 105)
save(fig, "e07_ptq_bits.png")
