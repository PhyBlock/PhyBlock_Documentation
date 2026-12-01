# PhyBlock 1.0 and 2.0

Both versions are built from the same 400 block-assembly scenes. Each scene is a structure of 2 to
22 blocks of eight shapes (cubes, three plank lengths, cylinders, half cylinders, triangular
prisms and arches) in five colours, annotated with each block's pose, layer and dependencies.

| | PhyBlock 1.0 | PhyBlock 2.0 |
|---|---|---|
| Who is tested | Vision-language models | Robot policies: imitation learning, VLAs, planners |
| Input | Goal image and a sheet of 16 candidate blocks | Agent-view and wrist images, proprioception, goal images, instruction |
| Output | Sequence of candidate block IDs | 7-D end-effector deltas and gripper command at 20 Hz |
| Execution | Blocks placed by teleport (Genesis) | Physical pick and place in MuJoCo 3 (robosuite 1.4) |
| Scoring | Precision, recall, F1 over the sequence | Success and block progress, symmetry-aware, structure at rest |
| Also includes | 2,200 VQA questions on 16 question types | Scripted oracle, LIBERO-format demonstrations |
| Docs | [Overview](v1/overview.md), [Evaluation](v1/evaluation.rst) | [Quick start](v2/quickstart.md) and the pages after it |

## From a scene to a PhyBlock 2.0 task

```{list-table}
:widths: 25 25 25 25

* - ![Goal structure of scene 029](_static/v2/goal_029.jpg)
  - ![Goal structure of scene 193 after settling](_static/v2/goal_193.jpg)
  - ![Table at the start of an episode](_static/v2/rollout_029_start.jpg)
  - ![Finished structure](_static/v2/rollout_029_end.jpg)
* - **1. Read the annotation.** Block poses, layers and dependencies; Euler angles are scipy extrinsic xyz in degrees.
  - **2. Settle under physics.** Scenes that slide more than 1.5 cm or tilt more than 5° are removed (13 of 400); settled poses become the goal.
  - **3. Lay out the supply.** Each goal block starts in its goal orientation with a random yaw of ±30°, next to the scene's distractors.
  - **4. Build and check.** Success: every goal block matched within 1.5 cm, structure at rest, gripper released.
```

See [Mapping from the original PhyBlock](v2/mapping.md) for the details of each step.

## Release status

```{note}
The PhyBlock 2.0 code and task data (problem files, initial states, goal images, oracle results)
are being prepared for public release. These pages document the release; links will be added
here and on the [project website](https://phyblock.github.io/) when it is out.
```
