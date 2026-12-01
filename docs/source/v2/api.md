# API reference

## `phyblock_sim.benchmark`

```python
get_benchmark_dict() -> dict[str, type]     # all registered suites
get_benchmark(name) -> type                  # usage: bench = get_benchmark("phyblock_l3")()
bench.get_num_tasks(); bench.get_task_names()
bench.get_task(i) -> Task
bench.get_task_problem_file_path(i) -> str
bench.get_task_init_states(i) -> np.ndarray (50, D)
bench.get_task_goal_images(i) -> dict[view, np.ndarray]
```

`Task` fields: `name, language, scene_id, level, levels, n_blocks, n_distractors, problem_file,
init_states_file, goal_images (paths), oracle_success`.

## `phyblock_sim.envs.wrappers.OffScreenRenderEnv(problem_file, **kwargs)`

Same interface as LIBERO:

- `reset()`, `step(a)`
- `set_init_state(state) -> obs`, `get_sim_state()`
- `check_success()`, `evaluate_structure() -> MatchResult`
- `language_instruction`, `close()`, `seed(s)`

The underlying robosuite environment is available as `.env`.

## `phyblock_sim.envs.PhyBlockAssembly` (robosuite environment)

Main arguments (the rest are robosuite `SingleArmEnv` arguments):

| Argument | Default | Meaning |
|---|---|---|
| `problem` | — | task JSON path or dict |
| `robots` | `"Panda"` | robot |
| `use_distractors` | `True` | include distractor blocks |
| `success_tol` | `0.015` | matching tolerance (m) |
| `free_xy` / `max_offset` | `True` / `0.08` | allow shifting the whole structure / maximum shift (m) |
| `yaw_range` | `π/6` | random yaw range of supply blocks (only used when `reset()` samples a layout) |
| `layout` | `"supply"` | `"goal"` puts the required blocks at their goal poses (for rendering or checks) |
| `stability_disp` / `stability_window` | `0.004` / `10` | displacement threshold / window length for "at rest" |
| `use_object_obs` | `True` | output privileged block poses |
| `camera_names`, `camera_heights`, `camera_widths` | agentview + wrist, 128, 128 | cameras |
| `noslip_iterations` | `5` | solver setting |

## `phyblock_sim.scene_data`

- `match_structure(goal_blocks, placed, tol, free_xy, origin, max_offset) -> MatchResult`:
  returns `success`, `progress`, `matched`, `errors`, `offset`.
- `euler_to_quat(euler_deg)`, `load_goal(scene_id)`, `load_candidates(scene_id)`.

---

## Repository layout

```
phyblock_sim/
├── MANUAL_en.md / MANUAL_zh.md   # this manual (English / Chinese)
├── README.md                     # short overview
├── blocks.py                 # block geometry, colliders, MJCF generation (python -m phyblock_sim.blocks regenerates the assets)
├── scene_data.py             # scene loading, conventions, symmetry-aware matching
├── benchmark.py              # LIBERO-style suite registry
├── oracle.py                 # scripted oracle
├── assets/{meshes,objects}/  # generated meshes and MJCF block files (committed)
├── envs/phyblock_env.py      # PhyBlockAssembly environment
├── envs/wrappers.py          # ControlEnv / OffScreenRenderEnv
├── tasks/problem.py          # original scene -> task definition
├── tasks/build.py            # builds all task data
├── tasks/generated/          # generated data (not in git)
└── scripts/{eval_policy.py, run_oracle.py}
```
