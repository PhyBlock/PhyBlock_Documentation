# Task definition

## Scene and frames

- The world origin is directly below the table centre. The table top is at z = 0.8 m and the
  table is 0.8 m × 1.4 m.
- The Panda base is at (-0.56, 0, 0.912), facing +x.
- The **build zone** is centred at (0.03, 0, 0.8) and marked by a faint grey rectangle on the table.
- The **supply area** has several parts:
  - a wide band between the robot and the build zone,
  - pockets on either side of the build zone,
  - narrow strips beside the robot base.

  These regions follow a measured map of where the Panda can reach with a top-down grasp
  (about 0.78 m from its base).
- Robot home pose: gripper pointing down at (-0.22, 0, 1.15), above the supply area and clear of
  tall structures.

## Blocks

8 shapes in 5 colours, all on a 5 cm grid:

| Type | Size (m) | Description |
|---|---|---|
| `cube` | 0.05 × 0.05 × 0.05 | cube |
| `cuboid1` | 0.05 × 0.05 × 0.025 | short flat block |
| `cuboid2` | 0.10 × 0.05 × 0.025 | medium plank |
| `cuboid3` | 0.15 × 0.05 × 0.025 | long plank |
| `cylinder` | diameter 0.05, height 0.10 | cylinder |
| `semi_cylinder` | 0.05 × 0.05 × 0.025 | half cylinder |
| `triangle` | hypotenuse 0.0707, height 0.0354, thickness 0.05 | right isosceles triangular prism |
| `arch` | 0.05 × 0.10 × 0.05, cut-out radius 0.0375 | arch |

Physical parameters follow the paper's ABS-plastic setting: density 1.04 g/cm³, sliding
friction 0.35.

## What a task contains

Each task corresponds to one original scene (`scene_id` 000–399).

- **Goal structure**: the original annotated structure after it has settled under this simulator's
  physics; see `goal_blocks` in `problems/<scene>.json`.
  - Positions are relative to the build-zone centre (x, y on the table, z above the table surface).
    Quaternions are (w, x, y, z).
  - Each block also keeps its original annotation (`pos_annotated` / `quat_annotated`), the original
    Euler angles `euler`, its layer `layer` and its dependencies `depend`.
- **Supply blocks**:
  - One block per goal block, in the orientation it has in the goal, with only a random yaw of ±30°.
  - The scene's non-required candidate blocks are added as **distractors** (count in `n_distractors`).
  - The robot must choose the right block, pick it up, turn it about the vertical axis and place it.
    No block ever needs to be flipped.
- **Language instruction**, e.g. *"build the structure shown in the goal image using two red
  arches, one blue cube and one orange triangular prism"*, listing the blocks to use.
- **Goal images**: renders of the settled goal structure from 4 cameras, 256×256:
  - `goal_front`: front view
  - `goal_side`: oblique side view
  - `goal_top`: top-down view
  - `agentview`: the same view as the policy's observation

  Distractors are not shown in the goal images.
- **Horizon**: `600 + 500 × number of blocks` control steps at 20 Hz, about 1.5 times the scripted
  oracle's pace.
