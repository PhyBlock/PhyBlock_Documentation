# Observations and actions

## Action (7-D, in [-1, 1])

robosuite's `OSC_POSE` controller, as in LIBERO:

| Dims | Meaning |
|---|---|
| 0–2 | end-effector position delta, scaled by 0.05 m (world frame) |
| 3–5 | end-effector orientation delta (axis-angle), scaled by 0.5 rad |
| 6 | gripper: -1 open, +1 close |

Control frequency is 20 Hz; the physics timestep is 2 ms.

## Observations (`obs` dict)

| key | shape | description |
|---|---|---|
| `agentview_image` | (H, W, 3) uint8 | third-person camera, from the far side of the table looking at the robot |
| `robot0_eye_in_hand_image` | (H, W, 3) uint8 | wrist camera |
| `robot0_eef_pos` | (3,) | end-effector position |
| `robot0_eef_quat` | (4,) | end-effector orientation, (x, y, z, w) |
| `robot0_gripper_qpos` / `_qvel` | (2,) | finger positions / velocities |
| `robot0_joint_pos_cos` / `_sin` / `robot0_joint_vel` | (7,) | joint state |
| `robot0_proprio-state` | (32,) | the proprioceptive entries above, concatenated |
| `blocks_pos` | (3N,) | **privileged**: positions of all supply blocks |
| `blocks_quat` | (4N,) | **privileged**: orientations of all supply blocks, (w, x, y, z) |
| `object-state` | (7N,) | `blocks_pos` and `blocks_quat` concatenated |

> ⚠️ **Images are upside down** (robosuite's OpenGL convention, same as LIBERO); flip them with
> `img[::-1]`. Goal images and images stored in hdf5 demonstrations are already upright.

- Set the resolution with `camera_heights` / `camera_widths` (default 128).
- Choose cameras with `camera_names` (default `("agentview", "robot0_eye_in_hand")`). Also
  available: `goal_front`, `goal_side`, `goal_top`, `frontview`, `birdview`, `sideview`.
- For vision-only evaluation, don't use the privileged `blocks_*` / `object-state` observations;
  you can turn them off with `use_object_obs=False`.
