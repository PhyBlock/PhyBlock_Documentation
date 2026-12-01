# Success and metrics

**Success** (`env.check_success()`) requires all three of:

1. **Every goal block is matched**: some block of the same type and colour lies within a
   **symmetric Hausdorff keypoint distance of 1.5 cm** of the goal pose.
   - The keypoints sample the block's shape, so its symmetries are handled automatically: a cube
     turned by 90° still matches, a plank turned by 90° does not.
   - Matching is one-to-one (Hungarian assignment within each type/colour class).
2. **The structure is at rest**: no matched block has moved more than 4 mm over the last 0.5 s
   (10 control steps).
3. **The blocks have been released**: no matched block is touching the gripper.

The whole structure may be shifted by up to ±8 cm from the build-zone centre (`max_offset`), but not
rotated. The supply area is more than 10 cm from the build zone, so a block still lying there can
never count as placed.

**Metrics**:

- `success`: 0/1.
- `progress`: the fraction of goal blocks that are matched. It is reported every step in
  `info["progress"]` and also available from `env.evaluate_structure().progress`. It is the
  manipulation counterpart of the original benchmark's recall: it tells "one block short" apart
  from "nothing built", which matters for long tasks.
- `info["n_matched"]`, `info["n_goal"]`: matched blocks / goal blocks.

The reward is sparse by default (1 on success). With `reward_shaping=True`, steps that are not yet
successful get `0.9 × progress`.
