#!/usr/bin/env bash
# Install remaining dependencies for extreme-parkour into the conda env "parkour".
set -x
set -e

ENV=/opt/conda/envs/parkour
PIP="$ENV/bin/pip"
IG=/root/gpufree-data/extreme-parkour/isaacgym/isaacgym/python
REPO=/root/gpufree-data/extreme-parkour/repo

# Isaac Gym python bindings (must run from its own dir: setup.py uses relative paths)
cd "$IG"
"$PIP" install -e .

# rsl_rl and legged_gym (editable, as in README)
cd "$REPO/rsl_rl"
"$PIP" install -e .
cd "$REPO/legged_gym"
"$PIP" install -e .

# Remaining deps from README/requirements
"$PIP" install "numpy<1.24" "setuptools==59.5.0" \
    pydelatin==0.2.4 pyfqmr wandb tqdm opencv-python ipdb flask \
    imageio matplotlib scipy tensorboard pyyaml pillow ninja

echo "INSTALL_REST_DONE"
