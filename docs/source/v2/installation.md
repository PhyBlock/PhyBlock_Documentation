# Installation

## Dependencies

| Component | Version |
|---|---|
| Python | 3.10 (`>=3.10,<3.12`) |
| robosuite | 1.4.1 (pinned) |
| MuJoCo | 3.1 – 3.3 (locked to 3.3.7) |
| numpy | < 2 |
| other | scipy, h5py, imageio, pillow, matplotlib, trimesh |

All dependencies are locked in `uv.lock`.

## With uv (recommended)

```bash
uv sync --locked
uv run python -c "import robosuite, mujoco; print(robosuite.__version__, mujoco.__version__)"
```

## With pip / conda

```bash
conda create -n phyblock python=3.10 -y && conda activate phyblock
pip install -e .            # reads pyproject.toml
```

## Rendering

- Headless servers: `export MUJOCO_GL=egl` (needs the NVIDIA driver's `libEGL`). On multi-GPU
  machines, pick a GPU with `MUJOCO_EGL_DEVICE_ID=<gpu>`.
- No GPU: `export MUJOCO_GL=osmesa` (needs OSMesa installed; slower).
- If you don't need images (state-only policies, or running the oracle), build the environment
  with `use_camera_obs=False, has_offscreen_renderer=False`.

The robosuite warning "No private macro file found" is harmless. An occasional
`EGLError ... __del__` at process exit is robosuite releasing its EGL context and does not affect
results.
