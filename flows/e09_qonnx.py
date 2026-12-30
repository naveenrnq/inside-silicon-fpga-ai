"""EP9: inspect the QONNX file Brevitas wrote (EP8): nodes, Quant attributes, cleanup, size, and check it runs."""
import os, numpy as np, onnx, torch
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.util.cleanup import cleanup_model
from qonnx.core.onnx_exec import execute_onnx
from common import *
style()
src = os.path.join(RESULTS, "mlp_w2a2_qonnx.onnx")
raw = ModelWrapper(src)
clean = cleanup_model(raw); clean.save(os.path.join(RESULTS, "mlp_w2a2_qonnx_clean.onnx"))
nodes = [(n.op_type, n.name) for n in clean.graph.node]
quants = []
for n in clean.graph.node:
    if n.op_type == "Quant":
        ins = [clean.get_initializer(i) for i in n.input[1:]]
        attrs = {a.name: onnx.helper.get_attribute_value(a) for a in n.attribute}
        w = clean.get_initializer(n.input[0])
        quants.append({"name": n.name, "scale_shape": list(np.shape(ins[0])) if ins[0] is not None else None,
            "scale_first": float(np.ravel(ins[0])[0]) if ins[0] is not None else None,
            "zeropt": float(np.ravel(ins[1])[0]) if ins[1] is not None else None,
            "bitwidth": float(np.ravel(ins[2])[0]) if ins[2] is not None else None,
            "signed": int(attrs.get("signed", 0)), "narrow": int(attrs.get("narrow", 0)),
            "on_weights": w is not None, "w_shape": list(w.shape) if w is not None else None})
# run the ONNX graph on 200 test images and compare with the PyTorch model from EP8
_, _, xte, yte = mnist(); X = (xte[:200].reshape(-1, 784) / 255.0).astype(np.float32)
iname = clean.graph.input[0].name; oname = clean.graph.output[0].name
pred = [int(np.argmax(execute_onnx(clean, {iname: X[i:i + 1]})[oname])) for i in range(len(X))]
import importlib.util, sys
spec = importlib.util.spec_from_file_location("e8", os.path.join(os.path.dirname(__file__), "e08_brevitas_qat.py"))
import brevitas.nn as qnn, torch.nn as nn
def qmlp(b):
    return nn.Sequential(qnn.QuantIdentity(bit_width=8, return_quant_tensor=True), qnn.QuantLinear(784, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True), qnn.QuantLinear(64, 64, bias=True, weight_bit_width=b),
        qnn.QuantReLU(bit_width=b, return_quant_tensor=True), qnn.QuantLinear(64, 10, bias=True, weight_bit_width=b))
net = qmlp(2); net.load_state_dict(torch.load(os.path.join(RESULTS, "mlp_w2a2.pt"))); net.eval()
with torch.no_grad(): tp = net(torch.tensor(X)).argmax(1).numpy().tolist()
agree = sum(a == b for a, b in zip(pred, tp)); correct = sum(int(a == b) for a, b in zip(pred, yte[:200]))
res = put("e09.json", {"nodes_raw": [n.op_type for n in raw.graph.node], "nodes_clean": [n[0] for n in nodes], "quants": quants,
    "size_bytes_qonnx": os.path.getsize(src), "onnx_vs_torch_agree_of_200": agree, "onnx_correct_of_200": correct,
    "input": iname, "output": oname})
print(res["nodes_clean"]); print(agree, correct)
# graph picture: data path on one row, weight Quant nodes above the Gemm they feed
data = [n for n in clean.graph.node if not (n.op_type == "Quant" and clean.get_initializer(n.input[0]) is not None)]
wq = {n.output[0]: n for n in clean.graph.node if n.op_type == "Quant" and clean.get_initializer(n.input[0]) is not None}
fig, ax = plt.subplots(figsize=(19, 5.2)); ax.axis("off"); ax.set_xlim(-0.6, len(data) + 0.6); ax.set_ylim(0, 1.25)
cmap = {"Quant": AM, "Gemm": CY, "Relu": MG}
def nodebox(x, y, label, c):
    ax.add_patch(plt.Rectangle((x + 0.08, y), 0.84, 0.3, fc=PANEL, ec=c, lw=3)); ax.text(x + 0.5, y + 0.15, label, ha="center", va="center", fontsize=15, color=c)
ax.text(-0.3, 0.35, "input", ha="center", va="center", color=DIM); ax.text(len(data) + 0.3, 0.35, "output", ha="center", va="center", color=DIM)
for i, n in enumerate(data):
    nodebox(i, 0.2, n.op_type, cmap.get(n.op_type, FG))
    ax.annotate("", (i + 0.08, 0.35), (i - 0.1 if i else -0.1, 0.35), arrowprops=dict(arrowstyle="->", color=DIM, lw=2))
    if n.op_type == "Gemm":
        for inp in n.input:
            if inp in wq:
                nodebox(i, 0.8, "Quant", AM); ax.text(i + 0.5, 0.74, "on weights", ha="center", va="top", color=AM, fontsize=12); ax.text(i + 0.5, 1.17, "2-bit", ha="center", color=DIM, fontsize=13)
                ax.annotate("", (i + 0.5, 0.5), (i + 0.5, 0.8), arrowprops=dict(arrowstyle="->", color=AM, lw=2))
ax.annotate("", (len(data) + 0.05, 0.35), (len(data) - 0.08, 0.35), arrowprops=dict(arrowstyle="->", color=DIM, lw=2))
ax.set_title("QONNX graph of the 2-bit MNIST network (after cleanup)", color=FG)
save(fig, "e09_graph.png")
