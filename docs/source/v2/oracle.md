# Demonstrations and the scripted oracle

## Scripted oracle

`ScriptedOracle` in `phyblock_sim/oracle.py` reads the true block poses from the simulator
(privileged information) and builds the structure block by block, in layer / dependency order,
with top-down grasps. For each block it:

1. Chooses a grasp axis: across a pair of parallel faces or, for wedges such as triangular prisms,
   one pad on a flat face and the other on a vertical edge.
2. Chooses the grasp height that gives the pads the most contact.
3. Chooses a target pose among the shape's symmetry-equivalent poses.
4. Chooses a wrist yaw within a measured reachable window.
5. Checks that the fingers and hand clear the neighbouring blocks.
6. After lifting, measures the block's actual pose in the gripper and corrects the place target
   (compensating for slip).
7. If the block ends up off its goal after release, picks it up and places it again.

It serves two purposes: checking that tasks can be done, and generating demonstrations.

```bash
# feasibility: one initial state per task; writes oracle_eval.json (needed by the *_verified suites)
uv run python -m phyblock_sim.scripts.run_oracle --suite phyblock_all --n_init 1 --workers 24 \
    --out phyblock_sim/tasks/generated/oracle_eval.json
```

## Generating demonstrations

```bash
uv run python -m phyblock_sim.scripts.run_oracle --suite phyblock_l2_verified --n_init 50 \
    --workers 24 --img 128 --demo_dir demos/ --out demos/oracle_log.json
```

Each task produces one `demos/<task>_demo.hdf5` containing only the successful episodes, in
LIBERO's layout:

```
data/                               attrs: problem_info (JSON), language_instruction, env_name, env_args, total
└── demo_<i>/                       attrs: num_samples
    ├── actions        (T, 7) float32
    ├── states         (T, D) float64      # replayable via env.set_init_state()
    ├── rewards, dones (T,)   uint8        # 1 only on the last step
    └── obs/
        ├── agentview_rgb     (T, H, W, 3) uint8   # already upright
        ├── eye_in_hand_rgb   (T, H, W, 3) uint8   # already upright
        ├── ee_pos (T,3), ee_ori (T,4), gripper_states (T,2), joint_states (T,7)
        └── robot0_joint_pos_cos/sin, robot0_joint_vel, robot0_gripper_qvel, robot0_proprio-state
```

The oracle takes about 330 control steps per block, so demonstrations are long: a 10-block task is
about 3,300 steps, or roughly 50 MB compressed at 128×128.
