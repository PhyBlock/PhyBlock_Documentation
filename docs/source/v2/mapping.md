# Mapping from the original PhyBlock

| Original PhyBlock | Here |
|---|---|
| 12 OBJ block assets | The OBJ meshes are used for visuals only (coloured body + dark edge lines). Collision shapes are rebuilt at the nominal 5 cm-grid size (boxes, cylinder, convex prisms; the arch is 8 convex pieces) and shrunk 0.5 mm per side. The original OBJs are about 0.6 mm larger than nominal, so using them would push neighbouring blocks apart |
| Scene JSON `position` / `euler` | The block's body pose. `euler` is scipy **extrinsic xyz, in degrees** (the Genesis convention). Of 5 candidate conventions, only this one leaves the 400 goal structures (almost) free of interpenetration |
| 16 candidate blocks (with orientation) | Supply = one block per goal block, plus the non-required candidates as distractors. 25 very crowded scenes cannot fit all their distractors and keep fewer |
| Goal JSON | The annotated structure after it settles under this simulator's physics. The original annotations were only rendered in Genesis, never simulated, and contain floating and overlapping blocks |
| VLM outputs a block-ID sequence → precision / recall / F1 | The robot actually builds → `success` / `progress` |
| Levels 1–4 | Suites `phyblock_l1` … `phyblock_l4` |

Physics settings:

- MuJoCo `multiccd` is enabled. Without it, convex-mesh blocks (triangular prisms, arches, ...)
  get a single contact point and keep rocking.
- `noslip_iterations = 5`.
- Contact dimension `condim = 6`: besides sliding friction there is torsional friction 0.005 and
  rolling friction 0.002, which keeps horizontal cylinders used as rollers from rolling away.
- robosuite's default elliptic friction cones are kept. With them, blocks resting on convex-mesh
  contacts show cm/s velocity jitter but almost no net motion, so "at rest" is judged by
  displacement ([Success and metrics](success.md)).
