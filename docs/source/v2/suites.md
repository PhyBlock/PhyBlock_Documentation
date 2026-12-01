# Task suites

| Suite | Tasks | Content |
|---|---|---|
| `phyblock_l1` | 53 | the Level-1 subset used by the original evaluation (level-2 scenes with fewer than 7 blocks) |
| `phyblock_l2` | 121 | original level 2 |
| `phyblock_l3` | 149 | original level 3 |
| `phyblock_l4` | 117 | original level 4 |
| `phyblock_all` | 387 | all physically valid scenes |
| `phyblock_10` | 10 | ten small 2–5-block scenes for quick debugging |
| `<suite>_verified` | 44 / 80 / 86 / 45 / 211 | only the tasks the scripted oracle solved |

- 13 of the 400 original scenes are excluded: after settling in simulation they moved more than
  1.5 cm sideways, rotated more than 5°, or kept creeping (the original annotation cannot stand
  still). The reasons are recorded in `build_report.json`.
- The `_verified` suites guarantee that at least one robot strategy can complete each task, which
  makes them good for training and debugging imitation learning. They are biased toward easier
  tasks, so report headline results on the full suites.
- Initial states: 50 per task, read with `bench.get_task_init_states(i)`. Across the 50 states, the
  order, placement, yaw and distractor positions of the supply blocks all differ.
