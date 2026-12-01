# PhyBlock 2.0 使用手册

*English version: see the PhyBlock 2.0 pages in this documentation.*

PhyBlock 2.0（代码包 `phyblock_sim`）把 PhyBlock 的积木搭建任务移植成一个机器人操作 benchmark，
运行环境为 **robosuite 1.4.1 + MuJoCo 3.3**，组织方式仿照 **LIBERO**：
按难度划分任务集（suite），每个任务固定 50 个初始状态，提供语言指令与目标图像、
统一的评测脚本，以及 LIBERO 格式的 hdf5 演示数据。

原 benchmark 让视觉语言模型（VLM）输出候选积木的编号序列，再把积木直接瞬移到位；
在这里，Panda 机械臂必须真正地把积木一块块抓起来，搭出目标结构。
原 benchmark 中的 VQA 题目不在本 benchmark 范围内。

---


## 1. 快速开始

```bash
cd PhyBlock                     # 本仓库
uv sync --locked                # 安装依赖（Python 3.10）
export MUJOCO_GL=egl            # 无显示器的服务器上用 EGL 离屏渲染
# 任务数据：解压随附的 phyblock_sim_generated.tar.gz，或自行生成（约 5 分钟）
uv run python -m phyblock_sim.tasks.build --workers 24
```

```python
import numpy as np
from phyblock_sim.benchmark import get_benchmark
from phyblock_sim.envs.wrappers import OffScreenRenderEnv

bench = get_benchmark("phyblock_l2")()           # 一个任务集
task = bench.get_task(0)
print(task.language)        # build the structure shown in the goal image using one red arch, ...
goal = bench.get_task_goal_images(0)             # {'goal_front': HxWx3, 'goal_side', 'goal_top', 'agentview'}

env = OffScreenRenderEnv(bench.get_task_problem_file_path(0), camera_heights=128, camera_widths=128)
env.reset()
obs = env.set_init_state(bench.get_task_init_states(0)[0])   # 固定初始状态 0
for t in range(env.env.horizon):
    action = np.zeros(7)                         # 换成你的策略
    obs, reward, done, info = env.step(action)
    if env.check_success() or done:
        break
print(env.check_success(), info["progress"])     # 是否成功 / 放对的积木比例
env.close()
```

---

## 2. 安装

### 依赖

| 组件 | 版本 |
|---|---|
| Python | 3.10（`>=3.10,<3.12`） |
| robosuite | 1.4.1（固定版本） |
| MuJoCo | 3.1 – 3.3（锁定在 3.3.7） |
| numpy | < 2 |
| 其他 | scipy, h5py, imageio, pillow, matplotlib, trimesh |

完整的依赖锁在 `uv.lock`。

### 用 uv 安装（推荐）

```bash
uv sync --locked
uv run python -c "import robosuite, mujoco; print(robosuite.__version__, mujoco.__version__)"
```

### 用 pip / conda 安装

```bash
conda create -n phyblock python=3.10 -y && conda activate phyblock
pip install -e .            # 读取 pyproject.toml
```

### 渲染

- 无显示器的服务器：`export MUJOCO_GL=egl`，需要 NVIDIA 驱动提供的 `libEGL`。多卡机器可以用
  `MUJOCO_EGL_DEVICE_ID=<gpu>` 指定 GPU。
- 没有 GPU：`export MUJOCO_GL=osmesa`（需要系统安装 OSMesa，速度较慢）。
- 不需要图像（只用状态，或只跑 oracle）时，构造环境时传 `use_camera_obs=False, has_offscreen_renderer=False`。

robosuite 启动时提示 “No private macro file found” 是正常的，可以忽略。
进程退出时偶尔打印 `EGLError ... __del__`，那是 robosuite 释放 EGL 上下文时的噪声，不影响结果。

---

## 3. 任务数据

任务数据由 `python -m phyblock_sim.tasks.build` 从原始的 `data/SCENEs_400_Goal_Jsons`
和 `data/SCENEs_400_Cand_Jsons` 生成，默认写到 `phyblock_sim/tasks/generated/`。
如果放在别处，用环境变量 `PHYBLOCK_TASK_DIR` 指向它。

```
generated/
├── problems/<scene>.json        # 任务定义：沉降后的目标位姿、桌面积木清单、语言、步数上限
├── init_states/<scene>.npz      # states: (50, D) MuJoCo 状态；block_poses: (50, N*7)
├── goal_images/<scene>_<view>.png   # 256x256 目标图，view ∈ goal_front/goal_side/goal_top/agentview
├── build_report.json            # 每个场景的沉降检查结果（是否有效、位移、转角）
└── oracle_eval.json             # 脚本 oracle 在每个任务上的结果（用于 *_verified 任务集）
```

生成过程是确定性的（每个场景有固定的随机种子）。常用参数：

```bash
uv run python -m phyblock_sim.tasks.build \
    --workers 24        # 并行进程数
    --n_init 50         # 每个任务的初始状态数
    --scenes 000 001    # 只生成部分场景
    --img_size 256      # 目标图分辨率
```

`oracle_eval.json` 由第 10 节的 oracle 脚本生成；随附的数据包里已经包含。

---

## 4. 任务定义

### 4.1 场景与坐标系

- 世界坐标系原点在桌面中心的正下方，桌面高度 z = 0.8 m，桌面尺寸 0.8 m × 1.4 m。
- Panda 底座位于 (-0.56, 0, 0.912)，面向 +x 方向。
- **搭建区**以 (0.03, 0, 0.8) 为中心，桌面上有一个淡灰色方框作为标记。
- **供料区**是机械臂和搭建区之间的一条宽带，加上搭建区两侧的口袋区和底座两侧的窄条。
  这些区域按实测的 Panda 俯抓可达范围（离底座约 0.78 m 以内）划定。
- 机械臂初始位姿：夹爪朝下，位于 (-0.22, 0, 1.15)，在供料区上方，不会挡住高的结构。

### 4.2 积木

8 种形状，5 种颜色，尺寸都是 5 cm 网格：

| 类型 | 尺寸（m） | 说明 |
|---|---|---|
| `cube` | 0.05 × 0.05 × 0.05 | 立方体 |
| `cuboid1` | 0.05 × 0.05 × 0.025 | 短扁块 |
| `cuboid2` | 0.10 × 0.05 × 0.025 | 中长条 |
| `cuboid3` | 0.15 × 0.05 × 0.025 | 长条 |
| `cylinder` | 直径 0.05，高 0.10 | 圆柱 |
| `semi_cylinder` | 0.05 × 0.05 × 0.025 | 半圆柱 |
| `triangle` | 斜边 0.0707，高 0.0354，厚 0.05 | 等腰直角三棱柱 |
| `arch` | 0.05 × 0.10 × 0.05，拱洞半径 0.0375 | 拱门 |

物理参数沿用论文对 ABS 塑料的设定：密度 1.04 g/cm³，滑动摩擦系数 0.35。

### 4.3 一个任务包含什么

每个任务对应原始的一个场景（`scene_id` 为 000–399）。

- **目标结构**：原始标注的结构在本仿真里自然落定之后的位姿，见 `problems/<scene>.json` 中的 `goal_blocks`。
  - 位置以搭建区中心为原点（x, y 是桌面坐标，z 是离桌面的高度），四元数顺序为 (w, x, y, z)。
  - 每个积木还保留原始标注 `pos_annotated` / `quat_annotated`、原始欧拉角 `euler`，
    以及层号 `layer` 和依赖关系 `depend`。
- **桌面积木（supply）**：
  - 每个目标积木对应一块，摆成它在目标里的朝向，只在水平面内随机转 ±30°。
  - 另外放入原场景候选集中的非必需积木作为**干扰物**（个数见 `n_distractors`）。
  - 机器人需要：选对积木 → 抓起 → 在水平面内转到正确角度 → 放到正确位置。
    积木不需要翻面。
- **语言指令**：形如 *"build the structure shown in the goal image using two red arches, one blue cube and one orange triangular prism"*，列出要用的积木。
- **目标图像**：沉降后的目标结构在 4 个相机下的渲染图（256×256）：
  - `goal_front`：正前方
  - `goal_side`：斜侧方
  - `goal_top`：俯视
  - `agentview`：与策略观测相同的视角

  目标图里不包含干扰物。
- **步数上限（horizon）**：`600 + 500 × 积木数` 个控制步（20 Hz），大约是脚本 oracle 用时的 1.5 倍。

---

## 5. 观测与动作

### 5.1 动作（7 维，取值 [-1, 1]）

使用 robosuite 的 `OSC_POSE` 控制器，与 LIBERO 相同：

| 维度 | 含义 |
|---|---|
| 0–2 | 末端位置增量，乘 0.05 m 得到实际位移（世界坐标系） |
| 3–5 | 末端姿态增量（轴角），乘 0.5 rad |
| 6 | 夹爪：-1 张开，+1 闭合 |

控制频率 20 Hz，物理步长 2 ms。

### 5.2 观测（`obs` 字典）

| key | 形状 | 说明 |
|---|---|---|
| `agentview_image` | (H, W, 3) uint8 | 第三人称相机，从桌子远端看向机器人 |
| `robot0_eye_in_hand_image` | (H, W, 3) uint8 | 腕部相机 |
| `robot0_eef_pos` | (3,) | 末端位置 |
| `robot0_eef_quat` | (4,) | 末端姿态，(x, y, z, w) |
| `robot0_gripper_qpos` / `_qvel` | (2,) | 夹爪手指位置 / 速度 |
| `robot0_joint_pos_cos` / `_sin` / `robot0_joint_vel` | (7,) | 关节状态 |
| `robot0_proprio-state` | (32,) | 上面这些本体信息拼接而成 |
| `blocks_pos` | (3N,) | **特权信息**：所有桌面积木的位置 |
| `blocks_quat` | (4N,) | **特权信息**：所有桌面积木的姿态，(w, x, y, z) |
| `object-state` | (7N,) | `blocks_pos` 和 `blocks_quat` 拼接 |

> ⚠️ **图像是上下颠倒的**（robosuite 的 OpenGL 约定，LIBERO 中也是这样），使用前做 `img[::-1]`。
> 目标图和 hdf5 演示中的图像已经翻正。

- 图像分辨率由 `camera_heights` / `camera_widths` 指定，默认 128。
- 相机由 `camera_names` 指定，默认 `("agentview", "robot0_eye_in_hand")`。还可以选
  `goal_front`、`goal_side`、`goal_top`、`frontview`、`birdview`、`sideview`。
- 做纯视觉策略的评测时，不要使用 `blocks_*` / `object-state` 这些特权观测；
  构造环境时可以传 `use_object_obs=False` 把它们关掉。

---

## 6. 成功判定与指标

**成功**（`env.check_success()`）要同时满足三个条件：

1. **每个目标积木都被匹配到**：存在一块类型、颜色都相同的积木，与目标位姿之间的
   **对称 Hausdorff 关键点距离 ≤ 1.5 cm**。
   - 关键点采样自积木的形状，因此积木的对称性会被自动考虑：立方体转 90° 仍然算对，
     长条转 90° 则不算。
   - 匹配是一对一的（同类积木之间用匈牙利算法分配）。
2. **结构静止**：被匹配到的积木在最近 0.5 s（10 个控制步）内的位移不超过 4 mm。
3. **已经松手**：被匹配到的积木都没有与夹爪接触。

整个结构可以相对搭建区中心整体平移，最多 ±8 cm（`max_offset`），但不能整体旋转。
供料区离搭建区超过 10 cm，所以还在供料区的积木不可能被算作“放对”。

**指标**：

- `success`：是否成功（0/1）。
- `progress`：被匹配到的目标积木所占的比例，每步写在 `info["progress"]` 里，
  也可以用 `env.evaluate_structure().progress` 获取。它相当于原 benchmark 的 recall，
  能区分“只差一块”和“完全没搭”，对长序列任务更有参考价值。
- `info["n_matched"]`、`info["n_goal"]`：已匹配块数 / 目标块数。

奖励默认是稀疏的：成功时为 1。传 `reward_shaping=True` 时，未成功的步给 `0.9 × progress`。

---

## 7. 任务集

| 任务集 | 任务数 | 内容 |
|---|---|---|
| `phyblock_l1` | 53 | 原评测中的 Level-1 子集：level-2 且少于 7 块的场景 |
| `phyblock_l2` | 121 | 原难度 level 2 |
| `phyblock_l3` | 149 | 原难度 level 3 |
| `phyblock_l4` | 117 | 原难度 level 4 |
| `phyblock_all` | 387 | 所有物理上有效的场景 |
| `phyblock_10` | 10 | 10 个 2–5 块的小场景，用于快速调试 |
| `<任务集>_verified` | 44 / 80 / 86 / 45 / 211 | 只保留脚本 oracle 搭成功的任务 |

- 400 个原始场景中有 13 个被剔除：在仿真里落定后侧移超过 1.5 cm、转动超过 5°，
  或者仍在缓慢移动（原标注本身无法静止）。原因记录在 `build_report.json` 里。
- `_verified` 任务集保证至少有一种机器人做法能完成，适合用来训练或调试模仿学习方法。
  但它偏向比较容易的任务，报告主结果时建议用完整的任务集。
- 初始状态：每个任务 50 个，用 `bench.get_task_init_states(i)` 读取。
  50 个初始状态里，积木的摆放顺序、在供料区里的位置、水平朝向和干扰物位置都不同。

---

## 8. 评测协议

推荐的协议与 LIBERO 一致：

- 每个任务从固定初始状态 0..K-1 各跑一次，推荐 **K = 10**；预算充足时可以用 K = 50。
- 每次最多 `horizon` 步，成功后立即停止。
- 报告每个任务集的平均 `success` 和平均 `progress`（先按任务取平均，再对任务取平均）。
- 注明是否使用了特权观测（`blocks_*`）、相机配置和图像分辨率。

用随附的评测脚本：

```bash
uv run python -m phyblock_sim.scripts.eval_policy \
    --suite phyblock_l2 \
    --policy my_pkg.my_policy:MyPolicy \
    --n_eval 10 --img 128 \
    --out results_l2.json
```

输出 JSON 中每一条记录包含 `task, level, init, success, progress`。

参考结果（脚本 oracle，使用特权位姿，每个任务只跑初始状态 0）：

| 任务集 | success | progress |
|---|---|---|
| L1 子集 | 0.83 | 0.92 |
| L2 | 0.66 | 0.88 |
| L3 | 0.58 | 0.87 |
| L4 | 0.38 | 0.78 |
| 全部 | 0.55 | 0.85 |
| 随机策略 | 0.00 | 0.00 |

---

## 9. 接入你自己的策略

评测脚本以 `模块:工厂` 的形式加载策略。工厂函数（或类）的签名是 `factory(task, goal_images)`，
返回一个对象，至少实现 `act(obs) -> np.ndarray(7)`，可以选择实现 `reset()`：

```python
# my_pkg/my_policy.py
import numpy as np

class MyPolicy:
    def __init__(self, task, goal_images):
        self.instruction = task.language                 # 语言指令
        self.goal = goal_images["goal_front"]            # 目标图（已翻正），也有 goal_side / goal_top / agentview
        self.model = ...                                 # 加载你的模型

    def reset(self):
        pass

    def act(self, obs):
        img = obs["agentview_image"][::-1]               # 翻正
        wrist = obs["robot0_eye_in_hand_image"][::-1]
        state = obs["robot0_proprio-state"]
        return np.clip(self.model(img, wrist, state, self.goal, self.instruction), -1, 1)
```

不用评测脚本、自己写循环时，按第 1 节的示例即可。
`task` 是一个 `Task` 对象，字段说明见第 12 节。

---

## 10. 演示数据与脚本 oracle

### 10.1 脚本 oracle

`phyblock_sim/oracle.py` 中的 `ScriptedOracle` 读取仿真里积木的真实位姿（特权信息），
按目标结构的层级 / 依赖顺序逐块俯抓并放置。每一块的流程是：

1. 选择抓取轴：沿一对平行面抓，或者对三棱柱这类楔形块，一侧压在平面上、另一侧压在竖直棱上。
2. 选择抓取高度：让指垫接触到的材料最多。
3. 选择目标姿态：在形状对称的若干等价姿态里挑一个。
4. 选择腕部朝向：在实测的可达角度窗口内。
5. 检查手指和手掌不会碰到相邻积木。
6. 抓起后测量积木在手中的实际位姿，据此修正放置目标（补偿抓取时的滑动）。
7. 松手后如果积木偏离目标，就重新抓起再放一次。

它的作用有两个：检查任务能否完成，以及生成演示数据。

```bash
# 可行性检查：每个任务跑 1 个初始状态，结果写入 oracle_eval.json（*_verified 任务集依赖它）
uv run python -m phyblock_sim.scripts.run_oracle --suite phyblock_all --n_init 1 --workers 24 \
    --out phyblock_sim/tasks/generated/oracle_eval.json
```

### 10.2 生成演示

```bash
uv run python -m phyblock_sim.scripts.run_oracle --suite phyblock_l2_verified --n_init 50 \
    --workers 24 --img 128 --demo_dir demos/ --out demos/oracle_log.json
```

每个任务生成一个 `demos/<task>_demo.hdf5`，只保存成功的回合。格式与 LIBERO 一致：

```
data/                               attrs: problem_info (JSON), language_instruction, env_name, env_args, total
└── demo_<i>/                       attrs: num_samples
    ├── actions        (T, 7) float32
    ├── states         (T, D) float64      # 可以用 env.set_init_state() 回放
    ├── rewards, dones (T,)   uint8        # 只有最后一步为 1
    └── obs/
        ├── agentview_rgb     (T, H, W, 3) uint8   # 已翻正
        ├── eye_in_hand_rgb   (T, H, W, 3) uint8   # 已翻正
        ├── ee_pos (T,3), ee_ori (T,4), gripper_states (T,2), joint_states (T,7)
        └── robot0_joint_pos_cos/sin, robot0_joint_vel, robot0_gripper_qvel, robot0_proprio-state
```

oracle 每块积木大约需要 330 个控制步，所以演示很长：
一个 10 块的任务约 3300 步，128×128 下压缩后约 50 MB。

---

## 11. 从原始 PhyBlock 到仿真的映射

| PhyBlock 原始设计 | 本仿真 |
|---|---|
| 12 个 OBJ 积木资产 | OBJ 模型只用于显示（彩色主体 + 黑色描边）。碰撞体按 5 cm 网格的标称尺寸重建（盒体、圆柱、凸棱柱；拱门由 8 个凸块组成），每边内缩 0.5 mm。原 OBJ 比标称尺寸大约 0.6 mm，直接用会让相邻积木互相挤压 |
| 场景 JSON 中的 `position` / `euler` | 积木刚体的位姿。`euler` 是 scipy 的 **extrinsic xyz、单位为度**（即 Genesis 的约定）。在 5 种候选约定里，只有这一种能让 400 个目标结构基本不互相穿插 |
| 16 个候选积木（带朝向） | 桌面积木 = 每个目标积木一块 + 非必需候选作为干扰物。25 个特别拥挤的场景放不下全部干扰物，少放了一部分 |
| 目标 JSON | 原始标注的结构在本仿真物理下落定后的位姿。原标注只用 Genesis 渲染过，从未仿真，里面有悬空和重叠的积木 |
| VLM 输出积木编号序列 → precision / recall / F1 | 机械臂真正搭建 → `success` / `progress` |
| Level 1–4 | 任务集 `phyblock_l1` … `phyblock_l4` |

物理设置：

- 开启 MuJoCo `multiccd`。不开时，凸网格积木（三棱柱、拱门等）只有一个接触点，会不停晃动。
- `noslip_iterations = 5`。
- 接触维度 `condim = 6`：除滑动摩擦外，还有扭转摩擦 0.005 和滚动摩擦 0.002，
  用来防止当滚轮用的横放圆柱自己滚走。
- 摩擦锥保留 robosuite 默认的 elliptic。在这种设置下，压在凸网格上的积木瞬时速度会有
  cm/s 级的抖动，但几乎不产生净位移，所以“静止”按位移判定（第 6 节）。

---

## 12. API 参考

### `phyblock_sim.benchmark`

```python
get_benchmark_dict() -> dict[str, type]     # 所有已注册的任务集
get_benchmark(name) -> type                  # 用法：bench = get_benchmark("phyblock_l3")()
bench.get_num_tasks(); bench.get_task_names()
bench.get_task(i) -> Task
bench.get_task_problem_file_path(i) -> str
bench.get_task_init_states(i) -> np.ndarray (50, D)
bench.get_task_goal_images(i) -> dict[view, np.ndarray]
```

`Task` 的字段：`name, language, scene_id, level, levels, n_blocks, n_distractors,
problem_file, init_states_file, goal_images (路径), oracle_success`。

### `phyblock_sim.envs.wrappers.OffScreenRenderEnv(problem_file, **kwargs)`

接口与 LIBERO 相同：

- `reset()`、`step(a)`
- `set_init_state(state) -> obs`、`get_sim_state()`
- `check_success()`、`evaluate_structure() -> MatchResult`
- `language_instruction`、`close()`、`seed(s)`

底层的 robosuite 环境可以通过 `.env` 访问。

### `phyblock_sim.envs.PhyBlockAssembly`（robosuite 环境）

主要参数（其余参数与 robosuite 的 `SingleArmEnv` 相同）：

| 参数 | 默认值 | 说明 |
|---|---|---|
| `problem` | — | 任务 JSON 的路径或 dict |
| `robots` | `"Panda"` | 机器人 |
| `use_distractors` | `True` | 是否放干扰物 |
| `success_tol` | `0.015` | 匹配容差（m） |
| `free_xy` / `max_offset` | `True` / `0.08` | 是否允许整体平移 / 最大平移量（m） |
| `yaw_range` | `π/6` | 桌面积木的随机水平转角范围（只在调用 `reset()` 随机采样时生效） |
| `layout` | `"supply"` | `"goal"` 表示必需积木直接摆在目标位置（用于渲染或检查） |
| `stability_disp` / `stability_window` | `0.004` / `10` | 静止判定的位移阈值 / 窗口长度 |
| `use_object_obs` | `True` | 是否输出特权积木位姿 |
| `camera_names`, `camera_heights`, `camera_widths` | agentview + 腕部, 128, 128 | 相机设置 |
| `noslip_iterations` | `5` | 求解器参数 |

### `phyblock_sim.scene_data`

- `match_structure(goal_blocks, placed, tol, free_xy, origin, max_offset) -> MatchResult`：
  返回 `success`、`progress`、`matched`、`errors`、`offset`。
- `euler_to_quat(euler_deg)`、`load_goal(scene_id)`、`load_candidates(scene_id)`。

---

## 13. 目录结构

```
phyblock_sim/
├── MANUAL_zh.md / MANUAL_en.md   # 本手册（中文 / 英文）
├── README.md                     # 简介
├── blocks.py                 # 积木几何、碰撞体与 MJCF 生成（python -m phyblock_sim.blocks 重新生成资产）
├── scene_data.py             # 读取场景、坐标约定、对称匹配
├── benchmark.py              # 任务集注册（LIBERO 风格）
├── oracle.py                 # 脚本 oracle
├── assets/{meshes,objects}/  # 生成好的网格和 MJCF 积木文件（已提交）
├── envs/phyblock_env.py      # PhyBlockAssembly 环境
├── envs/wrappers.py          # ControlEnv / OffScreenRenderEnv
├── tasks/problem.py          # 原始场景 → 任务定义
├── tasks/build.py            # 生成全部任务数据
├── tasks/generated/          # 生成的数据（不在 git 里）
└── scripts/{eval_policy.py, run_oracle.py}
```

---

## 14. 已知限制与常见问题

- **oracle 失败不代表任务做不了**：oracle 不会重新调整抓取，也不会扶起被碰倒的积木。
  15 块以上的大结构里，误差逐块累积，oracle 的成功率只有约 0.28。
- **结果有轻微随机性**：保存的 MuJoCo 状态不含求解器的 warm start，所以同一个初始状态
  重跑时，处在临界状态的接触事件可能有不同结果。比较方法时，请在多个初始状态上取平均。
- **速度**：每个控制步约 40–60 ms（多点接触的计算量较大），一个进程大约 20 步/秒，
  建议多进程并行评测。
- **积木不需要翻面**：每块积木一开始就是目标里的朝向，只需要在水平面内转动。
  如果想加大难度，可以修改 `tasks/problem.py` 里桌面积木的朝向，让任务包含翻面。
- **图像上下颠倒**：见第 5 节，使用前做 `[::-1]`。
- **想用别的机器人**：可以传 `robots="Sawyer"` 等，但供料区布局和初始位姿是按 Panda 标定的，
  需要相应调整 `DEFAULT_SUPPLY_REGIONS` 和初始位姿。

如果使用本 benchmark，请引用 PhyBlock（NeurIPS 2025）：

```bibtex
@article{ma2025phyblock,
  title={PhyBlock: A Progressive Benchmark for Physical Understanding and Planning via 3D Block Assembly},
  author={Ma, Liang and Wen, Jiajun and Lin, Min and Xu, Rongtao and Liang, Xiwen and Lin, Bingqian and Ma, Jun and Wang, Yongxin and Wei, Ziming and Lin, Haokun and others},
  journal={NeurIPS},
  year={2025}
}
```

