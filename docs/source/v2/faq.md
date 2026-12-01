# Known limitations and FAQ

- **Oracle failure doesn't mean a task can't be done.** The oracle never adjusts its grasp and
  can't pick up a block it has knocked over. On structures of 15 or more blocks, errors add up
  block by block and its success rate is only about 0.28.
- **Results are slightly random.** Saved MuJoCo states don't include the solver's warm start, so
  rerunning from the same initial state can turn out differently when a contact is on the edge.
  When comparing methods, average over several initial states.
- **Speed.** Each control step takes about 40–60 ms (multi-point contacts are expensive), so one
  process manages about 20 steps per second. Evaluate with several processes in parallel.
- **Blocks never need flipping.** Every block starts in its goal orientation and only has to be
  turned about the vertical axis. To make tasks harder, change the supply orientations in
  `tasks/problem.py` so that some blocks have to be flipped.
- **Images are upside down.** See [Observations and actions](observations.md); flip with `[::-1]`.
- **Other robots.** You can pass `robots="Sawyer"` and so on, but the supply layout and home pose
  were calibrated for the Panda; adjust `DEFAULT_SUPPLY_REGIONS` and the home pose accordingly.

If you use this benchmark, please cite PhyBlock (NeurIPS 2025):

```bibtex
@article{ma2025phyblock,
  title={PhyBlock: A Progressive Benchmark for Physical Understanding and Planning via 3D Block Assembly},
  author={Ma, Liang and Wen, Jiajun and Lin, Min and Xu, Rongtao and Liang, Xiwen and Lin, Bingqian and Ma, Jun and Wang, Yongxin and Wei, Ziming and Lin, Haokun and others},
  journal={NeurIPS},
  year={2025}
}
```
