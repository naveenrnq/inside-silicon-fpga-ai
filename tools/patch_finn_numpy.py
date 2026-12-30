"""Small compatibility patch for FINN with newer numpy (used for the series, Dec 2026).

FINN's AbsorbAddIntoMultiThreshold passes a numpy float32 to set_nodeattr("out_bias", ...),
which newer qonnx/protobuf versions reject with a TypeError. Wrapping it in float() fixes it.
Run this once inside your FINN virtual environment:  python tools/patch_finn_numpy.py
The official way to run FINN (its Docker image) does not need this patch."""
import finn.transformation.streamline.absorb as absorb

path = absorb.__file__
src = open(path).read()
old = 'threshold_op.set_nodeattr("out_bias", out_bias)'
new = 'threshold_op.set_nodeattr("out_bias", float(out_bias))'
if new in src:
    print("already patched:", path)
elif old in src:
    open(path, "w").write(src.replace(old, new))
    print("patched:", path)
else:
    print("pattern not found; your FINN version may already be fixed:", path)
