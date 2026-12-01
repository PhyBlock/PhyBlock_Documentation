# Quick start

```{note}
The PhyBlock 2.0 code and task data are being prepared for public release; the repository and
data links will be added to these pages and to the [project website](https://phyblock.github.io/).
```

```bash
cd PhyBlock                     # this repository
uv sync --locked                # install dependencies (Python 3.10)
export MUJOCO_GL=egl            # off-screen rendering on headless servers
# task data: unpack the provided phyblock_sim_generated.tar.gz, or build it (~5 min)
uv run python -m phyblock_sim.tasks.build --workers 24
```

```python
import numpy as np
from phyblock_sim.benchmark import get_benchmark
from phyblock_sim.envs.wrappers import OffScreenRenderEnv

bench = get_benchmark("phyblock_l2")()           # a task suite
task = bench.get_task(0)
print(task.language)        # build the structure shown in the goal image using one red arch, ...
goal = bench.get_task_goal_images(0)             # {'goal_front': HxWx3, 'goal_side', 'goal_top', 'agentview'}

env = OffScreenRenderEnv(bench.get_task_problem_file_path(0), camera_heights=128, camera_widths=128)
env.reset()
obs = env.set_init_state(bench.get_task_init_states(0)[0])   # fixed initial state 0
for t in range(env.env.horizon):
    action = np.zeros(7)                         # replace with your policy
    obs, reward, done, info = env.step(action)
    if env.check_success() or done:
        break
print(env.check_success(), info["progress"])     # success / fraction of goal blocks placed
env.close()
```
