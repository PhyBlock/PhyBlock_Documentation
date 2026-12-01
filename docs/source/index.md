# PhyBlock Documentation

PhyBlock (NeurIPS 2025) is a progressive benchmark for physical understanding and planning
through 3D block assembly. It comes in two versions:

- **PhyBlock 1.0** evaluates vision-language models: 400 block-assembly planning tasks over four
  difficulty levels, plus 2,200 visual question answering (VQA) samples.
- **PhyBlock 2.0** turns the assembly task into a robot manipulation benchmark. A Franka Panda in
  robosuite 1.4 + MuJoCo 3 has to physically build the goal structure: 387 tasks, LIBERO-style
  suites, 50 fixed initial states per task, goal images and language instructions.

<video src="_static/v2/rollout_193.mp4" poster="_static/v2/rollout_193_start.jpg" autoplay muted loop playsinline controls width="100%"></video>

*PhyBlock 2.0, scene 193 (level 4, 18 blocks), built by the scripted oracle at 21× speed. The
inset shows the goal image given to the policy.*

Project website: <https://phyblock.github.io/> · Paper: <https://arxiv.org/abs/2506.08708>

```{toctree}
:maxdepth: 1
:caption: Overview

overview
citation
```

```{toctree}
:maxdepth: 1
:caption: PhyBlock 2.0 (robot manipulation)

v2/quickstart
v2/installation
v2/task-data
v2/tasks
v2/observations
v2/success
v2/suites
v2/evaluation
v2/policy
v2/oracle
v2/mapping
v2/api
v2/faq
```

```{toctree}
:maxdepth: 1
:caption: PhyBlock 1.0 (VLM evaluation)

v1/overview
v1/evaluation
```

```{toctree}
:maxdepth: 1
:caption: 中文

zh/manual
```
