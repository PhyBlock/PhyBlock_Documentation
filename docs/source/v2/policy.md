# Plugging in your policy

The evaluation script loads a policy given as `module:factory`. The factory (a function or a class)
is called as `factory(task, goal_images)` and must return an object with `act(obs) -> np.ndarray(7)`
and, optionally, `reset()`:

```python
# my_pkg/my_policy.py
import numpy as np

class MyPolicy:
    def __init__(self, task, goal_images):
        self.instruction = task.language                 # language instruction
        self.goal = goal_images["goal_front"]            # goal image (upright); also goal_side / goal_top / agentview
        self.model = ...                                 # load your model

    def reset(self):
        pass

    def act(self, obs):
        img = obs["agentview_image"][::-1]               # flip upright
        wrist = obs["robot0_eye_in_hand_image"][::-1]
        state = obs["robot0_proprio-state"]
        return np.clip(self.model(img, wrist, state, self.goal, self.instruction), -1, 1)
```

To write your own loop instead of using the script, follow the example in [Quick start](quickstart.md). `task` is a
`Task` object; its fields are listed in [API reference](api.md).
