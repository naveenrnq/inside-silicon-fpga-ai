"""EP14: run FINN's build_dataflow up to the estimate reports for the KV260 (no Vivado needed for this part).
The full bitfile build uses finn_build/dataflow_build_config.json and needs Vivado/Vitis 2024.2 + Docker."""
import os, json, shutil
import finn.builder.build_dataflow as build
import finn.builder.build_dataflow_config as build_cfg
from common import RESULTS, ROOT, put
out = os.path.join(ROOT, "build", "finn_estimates")
shutil.rmtree(out, ignore_errors=True)
rows = {}
for tag, mf in [("in8", "mlp_w2a2_qonnx.onnx"), ("in2", "mlp_w2a2_in2_qonnx.onnx")]:
  for fps in [10000, 100000, 1000000]:
      od = f"{out}/{tag}_fps{fps}"
      cfg = build.DataflowBuildConfig(output_dir=od, target_fps=fps, synth_clk_period_ns=10.0, mvau_wwidth_max=80,
          fpga_part="xck26-sfvc784-2LV-c", steps=build_cfg.estimate_only_dataflow_steps,
          generate_outputs=[build_cfg.DataflowOutputType.ESTIMATE_REPORTS])
      build.build_dataflow_cfg(os.path.join(RESULTS, mf), cfg)
      rep = {}
      for f in os.listdir(f"{od}/report"):
          if f.endswith(".json"): rep[f] = json.load(open(f"{od}/report/{f}"))
      hw = json.load(open(f"{od}/final_hw_config.json")) if os.path.exists(f"{od}/final_hw_config.json") else None
      rows[f"{tag}_{fps}"] = {"reports": rep, "hw_config": hw, "files": sorted(os.listdir(od))}
      print(fps, list(rep))
put("e14.json", rows)
