"""EP8: quantization-aware training with Brevitas on MNIST, compared with rounding after training (EP7)."""
import numpy as np, torch, torch.nn as nn, time, json
import brevitas.nn as qnn
from common import *
seed(0); style()
xtr, ytr, xte, yte = mnist()
Xtr = torch.tensor(xtr.reshape(-1, 784) / 255.0, dtype=torch.float32); Ytr = torch.tensor(ytr.astype(np.int64))
Xte = torch.tensor(xte.reshape(-1, 784) / 255.0, dtype=torch.float32); Yte = torch.tensor(yte.astype(np.int64))

def qmlp(b):
    return nn.Sequential(
        qnn.QuantIdentity(bit_width=8, return_quant_tensor=True),
        qnn.QuantLinear(784, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True),
        qnn.QuantLinear(64, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True),
        qnn.QuantLinear(64, 10, bias=True, weight_bit_width=b))

def train(net, epochs=5):
    opt = torch.optim.Adam(net.parameters(), 1e-3); t = time.time()
    for ep in range(epochs):
        net.train(); perm = torch.randperm(len(Xtr))
        for i in range(0, len(Xtr), 128):
            idx = perm[i:i + 128]; opt.zero_grad(); nn.functional.cross_entropy(net(Xtr[idx]), Ytr[idx]).backward(); opt.step()
    net.eval()
    with torch.no_grad(): a = float((net(Xte).argmax(1) == Yte).float().mean())
    return a, time.time() - t

rows = []
ptq = {r["bits"]: r["acc"] for r in json.load(open(os.path.join(RESULTS, "e07.json")))["ptq"]}
for b in [8, 4, 3, 2]:
    seed(0); net = qmlp(b); a, s = train(net)
    rows.append({"bits": b, "qat_acc": a, "ptq_acc": ptq.get(b), "train_s": s}); print(rows[-1])
    if b in (4, 2):
        torch.save(net.state_dict(), os.path.join(RESULTS, f"mlp_w{b}a{b}.pt"))
        from brevitas.export import export_qonnx
        export_qonnx(net, torch.randn(1, 784), export_path=os.path.join(RESULTS, f"mlp_w{b}a{b}_qonnx.onnx"))
# what the 2-bit weights of layer 2 look like
seed(0); net = qmlp(2); net.load_state_dict(torch.load(os.path.join(RESULTS, "mlp_w2a2.pt")))
qw = net[3].quant_weight(); iw = (qw.value / qw.scale).round().detach().numpy().astype(int)
vals, counts = np.unique(iw, return_counts=True)
put("e08.json", {"rows": rows, "w2_layer2_int_values": vals.tolist(), "w2_layer2_counts": counts.tolist(),
                  "w2_layer2_scale": float(qw.scale.detach().reshape(-1)[0])})
fig, ax = plt.subplots(figsize=(13, 6.5)); x = np.arange(len(rows)); wd = 0.36
p1 = [100 * (r["ptq_acc"] or 0) for r in rows]; p2 = [100 * r["qat_acc"] for r in rows]
ax.bar(x - wd / 2, p1, wd, color=RD, label="rounded after training (EP 7)"); ax.bar(x + wd / 2, p2, wd, color=GR, label="trained with Brevitas (QAT)")
for i in range(len(rows)):
    ax.text(i - wd / 2, p1[i] + 1.5, f"{p1[i]:.1f}", ha="center"); ax.text(i + wd / 2, p2[i] + 1.5, f"{p2[i]:.1f}", ha="center")
ax.set_xticks(x); ax.set_xticklabels([f"{r['bits']}-bit" for r in rows]); ax.set_ylim(0, 110); ax.set_ylabel("MNIST test accuracy (%)")
ax.set_title("784-64-64-10 network, 5 epochs, same seed"); ax.legend(loc="lower left")
save(fig, "e08_qat_vs_ptq.png")
fig, ax = plt.subplots(figsize=(10, 6)); ax.bar([str(v) for v in vals], counts, color=CY)
ax.set_xlabel("integer weight value"); ax.set_ylabel("count"); ax.set_title(f"2-bit weights of layer 2 (64 x 64 = 4096), scale {float(qw.scale.detach().reshape(-1)[0]):.4f}")
save(fig, "e08_w2_hist.png")
