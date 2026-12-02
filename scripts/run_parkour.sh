#!/usr/bin/env bash
# Run extreme-parkour training/play scripts with the environment needed on
# this machine (RTX 4090 / Ada sm_89 with torch 1.10.0+cu113):
#  - torch/lib must be on LD_LIBRARY_PATH so TorchScript can load libnvrtc.so.11.2
#  - PYTORCH_JIT=0 avoids NVRTC 11.3 not knowing the sm_89 architecture
#
# Usage (from anywhere):
#   bash /root/gpufree-data/scripts/run_parkour.sh train.py --exptid 01-01-myrun --device cuda:0 --no_wandb
#   bash /root/gpufree-data/scripts/run_parkour.sh play.py --exptid 01-01 --web
set -euo pipefail

ENV=/opt/conda/envs/parkour
SCRIPTS=/root/gpufree-data/extreme-parkour/repo/legged_gym/legged_gym/scripts

# NVRTC 11.8 (installed via pip) supports Ada/sm_89; torch 1.10's bundled
# NVRTC 11.3 does not, which is why it must come first on the library path.
export LD_LIBRARY_PATH="$ENV/lib/python3.8/site-packages/nvidia/cuda_nvrtc/lib:$ENV/lib/python3.8/site-packages/torch/lib:${LD_LIBRARY_PATH:-}"
export PYTHONUNBUFFERED=1

cd "$SCRIPTS"
exec "$ENV/bin/python" "$@"
