#!/usr/bin/env bash
# Creates a separate Python environment for FINN (episodes 12 and 14) on Linux or WSL2.
# Usage:  bash tools/setup_finn_env.sh        then:  source .venv-finn/bin/activate
set -e
python3 -m venv .venv-finn
source .venv-finn/bin/activate
pip install --upgrade pip
pip install --no-deps "git+https://github.com/Xilinx/finn.git@893210c3918371cde59fdb58731393e77e5b6042"
pip install -r requirements-finn.txt
python tools/patch_finn_numpy.py
mkdir -p build/finn_root build/finn_tmp
echo
echo "Done. Before running FINN scripts, in every new terminal:"
echo "  source .venv-finn/bin/activate"
echo "  export FINN_ROOT=\$PWD/build/finn_root"
echo "  export FINN_BUILD_DIR=\$PWD/build/finn_tmp"
