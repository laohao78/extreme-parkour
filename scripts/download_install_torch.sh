#!/usr/bin/env bash
set -euo pipefail

WHEELS=/root/gpufree-data/extreme-parkour/wheels
PIP=/opt/conda/envs/parkour/bin/pip
BASE=https://mirrors.aliyun.com/pytorch-wheels/cu113
TORCH=torch-1.10.0+cu113-cp38-cp38-linux_x86_64.whl
TV=torchvision-0.11.1+cu113-cp38-cp38-linux_x86_64.whl

mkdir -p "$WHEELS"
cd "$WHEELS"

echo "[1/3] downloading torch"
curl -fL --retry 5 --retry-delay 3 --connect-timeout 20 \
  -o "$TORCH" "$BASE/torch-1.10.0%2Bcu113-cp38-cp38-linux_x86_64.whl"
echo "[2/3] downloading torchvision"
curl -fL --retry 5 --retry-delay 3 --connect-timeout 20 \
  -o "$TV" "$BASE/torchvision-0.11.1%2Bcu113-cp38-cp38-linux_x86_64.whl"

ls -lh "$TORCH" "$TV"
echo "[3/3] pip install local wheels"
"$PIP" install "./$TORCH" "./$TV"

echo "TORCH_INSTALL_DONE"
