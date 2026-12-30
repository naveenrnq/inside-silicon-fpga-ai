"""EP12: FINN's front end in Python (no Vivado): QONNX -> FINN-ONNX -> streamline -> hardware layers,
then execute the graph in Python and set folding (PE, SIMD) by hand to see cycles per image."""
import os, numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.datatype import DataType
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.infer_datatypes import InferDataTypes
from qonnx.transformation.fold_constants import FoldConstants
from qonnx.transformation.general import GiveUniqueNodeNames, GiveReadableTensorNames, RemoveStaticGraphInputs
from qonnx.transformation.bipolar_to_xnor import ConvertBipolarMatMulToXnorPopcount
from qonnx.util.cleanup import cleanup_model
from finn.transformation.qonnx.convert_qonnx_to_finn import ConvertQONNXtoFINN
from finn.transformation.streamline import Streamline
from finn.transformation.streamline.round_thresholds import RoundAndClipThresholds
from finn.transformation.streamline.reorder import MoveScalarLinearPastInvariants
import finn.transformation.streamline.absorb as absorb
import finn.transformation.fpgadataflow.convert_to_hw_layers as to_hw
from finn.transformation.fpgadataflow.create_dataflow_partition import CreateDataflowPartition
import qonnx.core.onnx_exec as oxe
from common import *
style()
m = cleanup_model(ModelWrapper(os.path.join(RESULTS, "mlp_w2a2_qonnx.onnx")))
log = {}
def ops(model): return [n.op_type for n in model.graph.node]
m = m.transform(ConvertQONNXtoFINN()); log["finn_onnx"] = ops(m)
for t in [GiveUniqueNodeNames(), GiveReadableTensorNames(), InferShapes(), FoldConstants(), RemoveStaticGraphInputs()]: m = m.transform(t)
m = m.transform(MoveScalarLinearPastInvariants()); m = m.transform(Streamline())

m = m.transform(RoundAndClipThresholds()); m = m.transform(InferDataTypes()); m = m.transform(Streamline())
log["streamlined"] = ops(m)
m.save(os.path.join(RESULTS, "e12_streamlined.onnx"))
_, _, xte, yte = mnist(); N = 300
X = (xte[:N].reshape(-1, 784) / 255.0).astype(np.float32)
iname, oname = m.graph.input[0].name, m.graph.output[0].name
def run(model):
    return [int(np.argmax(oxe.execute_onnx(model, {iname: X[i:i + 1]})[oname])) for i in range(N)]
p_stream = run(m)
m2 = m.transform(to_hw.InferQuantizedMatrixVectorActivation()); m2 = m2.transform(to_hw.InferThresholdingLayer())
m2 = m2.transform(InferShapes()); m2 = m2.transform(GiveUniqueNodeNames())
log["hw_layers"] = ops(m2)
mv = []
for n in m2.graph.node:
    if n.op_type.startswith("MVAU") or n.op_type == "MVAU":
        from qonnx.custom_op.registry import getCustomOp
        inst = getCustomOp(n); mv.append({"name": n.name, "MW": inst.get_nodeattr("MW"), "MH": inst.get_nodeattr("MH"),
            "wdt": inst.get_nodeattr("weightDataType"), "idt": inst.get_nodeattr("inputDataType"), "odt": inst.get_nodeattr("outputDataType"),
            "noActivation": inst.get_nodeattr("noActivation")})
try:
    p_hw = run(m2); agree_hw = sum(a == b for a, b in zip(p_stream, p_hw))
except Exception as e:
    p_hw = None; agree_hw = f"python exec of hw layers not available: {type(e).__name__}: {str(e)[:120]}"
acc = sum(int(a == b) for a, b in zip(p_stream, yte[:N])) / N
# folding: cycles per image for each MVAU = (MH/PE) * (MW/SIMD); the slowest layer sets the throughput
fold = []
for cfg in [{"name": "fully folded", "ps": [(1, 1), (1, 1), (1, 1)]},
            {"name": "only layer 1 sped up", "ps": [(16, 49), (1, 1), (1, 1)]},
            {"name": "balanced at 64 cycles", "ps": [(16, 49), (8, 8), (10, 1)]},
            {"name": "balanced at 16 cycles", "ps": [(32, 98), (16, 16), (10, 4)]}]:
    cyc = [(L["MH"] // pe) * (L["MW"] // simd) for L, (pe, simd) in zip(mv, cfg["ps"])]
    lanes = [pe * simd for pe, simd in cfg["ps"]]
    fold.append({"name": cfg["name"], "pe_simd": cfg["ps"], "cycles": cyc, "bottleneck": max(cyc), "mac_lanes": sum(lanes),
                 "fps_at_100MHz": 100e6 / max(cyc)})
put("e12.json", {"log": log, "mvau": mv, "acc_streamlined_300": acc, "hw_vs_streamlined_agree": agree_hw, "fold": fold})
print(log); print(mv); print(acc, agree_hw); [print(f) for f in fold]
