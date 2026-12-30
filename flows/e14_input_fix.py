"""EP14 helper: the same 2-bit network, but the input pixels quantized to 2 bits instead of 8,
so FINN's input thresholding layer needs 3 thresholds per pixel instead of 255."""
import numpy as np, torch, torch.nn as nn, time
import brevitas.nn as qnn
from brevitas.export import export_qonnx
from common import *
seed(0)
xtr, ytr, xte, yte = mnist()
Xtr = torch.tensor(xtr.reshape(-1, 784) / 255.0, dtype=torch.float32); Ytr = torch.tensor(ytr.astype(np.int64))
Xte = torch.tensor(xte.reshape(-1, 784) / 255.0, dtype=torch.float32); Yte = torch.tensor(yte.astype(np.int64))
net = nn.Sequential(qnn.QuantIdentity(bit_width=2, return_quant_tensor=True),
    qnn.QuantLinear(784, 64, bias=True, weight_bit_width=2), qnn.QuantReLU(bit_width=2, return_quant_tensor=True),
    qnn.QuantLinear(64, 64, bias=True, weight_bit_width=2), qnn.QuantReLU(bit_width=2, return_quant_tensor=True),
    qnn.QuantLinear(64, 10, bias=True, weight_bit_width=2))
opt = torch.optim.Adam(net.parameters(), 1e-3)
for ep in range(5):
    net.train(); perm = torch.randperm(len(Xtr))
    for i in range(0, len(Xtr), 128):
        idx = perm[i:i + 128]; opt.zero_grad(); nn.functional.cross_entropy(net(Xtr[idx]), Ytr[idx]).backward(); opt.step()
net.eval()
with torch.no_grad(): a = float((net(Xte).argmax(1) == Yte).float().mean())
export_qonnx(net, torch.randn(1, 784), export_path=os.path.join(RESULTS, "mlp_w2a2_in2_qonnx.onnx"))
put("e14_in2.json", {"acc": a}); print("acc", a)
