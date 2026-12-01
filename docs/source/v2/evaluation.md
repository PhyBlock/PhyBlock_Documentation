# Evaluation protocol

We recommend the LIBERO protocol:

- Run each task once from fixed initial states 0..K-1; we recommend **K = 10** (K = 50 if your
  budget allows).
- Each run has at most `horizon` steps and stops as soon as it succeeds.
- Report mean `success` and mean `progress` per suite (average over a task's runs, then over
  tasks).
- State whether privileged observations (`blocks_*`) were used, and give the camera setup and image
  resolution.

With the provided script:

```bash
uv run python -m phyblock_sim.scripts.eval_policy \
    --suite phyblock_l2 \
    --policy my_pkg.my_policy:MyPolicy \
    --n_eval 10 --img 128 \
    --out results_l2.json
```

Each record in the output JSON has `task, level, init, success, progress`.

Reference results (scripted oracle with privileged poses, initial state 0 only):

| Suite | success | progress |
|---|---|---|
| L1 subset | 0.83 | 0.92 |
| L2 | 0.66 | 0.88 |
| L3 | 0.58 | 0.87 |
| L4 | 0.38 | 0.78 |
| all | 0.55 | 0.85 |
| random policy | 0.00 | 0.00 |
