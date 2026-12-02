# Isaac Gym must be imported before torch.
import isaacgym
from isaacgym import gymapi

import torch

print("isaacgym imported from:", isaacgym.__file__)
print("torch:", torch.__version__)
print("cuda available:", torch.cuda.is_available())
print("device count:", torch.cuda.device_count())
print("device name:", torch.cuda.get_device_name(0))
print("capability:", torch.cuda.get_device_capability(0))
x = torch.ones(1024, 1024, device="cuda")
print("gpu tensor sum:", x.sum().item())

gym = gymapi.acquire_gym()
sim_params = gymapi.SimParams()
sim_params.up_axis = gymapi.UP_AXIS_Z
sim_params.use_gpu_pipeline = True
sim_params.physx.use_gpu = True
sim_params.physx.num_threads = 4
sim = gym.create_sim(0, 0, gymapi.SIM_PHYSX, sim_params)
print("sim created:", sim is not None)
gym.destroy_sim(sim)
print("VERIFY_OK")
