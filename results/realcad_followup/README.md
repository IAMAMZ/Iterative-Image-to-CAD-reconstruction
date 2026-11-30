# RealCAD follow-up: the gate fix (aligned depth, view weights, hand-over), 2026-11-30

Exploratory follow-up to the pre-registered RealCAD runs (`results/realcad`), recorded as
Deviation 8 in `results/realcad/PLAN.md`. Code: branch `audit-fixes` (`69d835e4`), Gemini Flash
(`gemini-3.8-flash`), same round-0 programs as the original runs (`--init`), so every comparison
is paired by start. Total spend about $27.

## The gate fix

The pre-registered RealCAD gate scored silhouettes only, with every view weight 1
(`--gate-signal mask --no-weights`). The fixed gate:

- **Depth in the gate:** score = weighted silhouette IoU − weighted depth error, where the target
  depth is aligned to the candidate per view (`--depth-align scale_shift`, gain kept in [0.25, 4]).
- **View weights for estimated depth:** cross-view consistency with tolerance 0.06 (`--weight-tol`),
  set on dev part 7186 (good cameras: weights 0.63–0.78 at 0.03, 0.91–0.97 at 0.06).
- **Hand-over:** a part with no view weight ≥ 0.5 runs as the VLM-judge loop (`--handover judge`).

Flags: `--arm geo --mask-fit --bbox-from masks --depth-align scale_shift --rounds 6 --sandbox`,
plus `--weight-tol 0.06 --handover judge` (estimated poses) or `--no-weights` (GT poses).

## Results

### GT poses, depth added (`camdepth/`, 48 parts, $16.63)

Only change from the original `rc_cam/geo`: the gate also scores depth.

| | final 3D IoU (rule a) | repaired meshes |
|---|---|---|
| new gate (silhouette + depth) | 0.677 | 0.802 |
| old gate (silhouette only) | 0.697 | 0.781 |
| VLM judge loop | 0.676 | 0.772 |

new − old: −0.020 [−0.084, +0.034] (rule a; two finals came out with open STL meshes from valid
CAD solids and score 0) / +0.021 [−0.010, +0.054] (repaired). Gate decision accuracy on its own
edits: **77%** [68, 86] (old 69%), harmful kept 20% (23%), helpful rejected 25% (40%).

### Estimated (VGGT) poses, Ours + hand-over (`handover/`, 18 + 30 parts, about $9)

18 of 48 eval parts have a trusted view at tolerance 0.06 (`handover/trusted_parts.txt`): run with
the new gate. The other 30 hand over to the judge, i.e. the existing `rc_img/premise` results.

| 48 parts | IoU | Chamfer ×10³ | $/part |
|---|---|---|---|
| Gemini one-shot | 0.592 | 2.52 | 0.11 |
| VLM judge loop | 0.580 | 2.12 | 0.51 |
| Ours (silhouette gate on every part) | 0.545 | 2.56 | 0.63 |
| **Ours + hand-over** | **0.607** | **2.41** | **0.53** |

Ours + hand-over − old ours +0.062 [+0.013, +0.114]; − judge +0.027 [−0.005, +0.067]
(repaired +0.012); − one-shot +0.016 [−0.042, +0.073]. On the 18 gate parts alone: new gate
0.606, old gate 0.625, one-shot 0.622, judge 0.534 — the gain comes from routing, not from depth.

### Replays on recorded edits (`scripts/replay_gate_cam*.py`)

Gate recomputed from the saved renders; the silhouette-only replay matches the logged decisions
exactly (232/232 and 228/228).

| GT poses, decisive edits | correct | harmful kept | helpful rejected |
|---|---|---|---|
| `rc_cam/geo` edits (162), silhouette only | 69% | 23% | 40% |
| same edits, silhouette + depth | 79% | 18% | 24% |
| `rc_cam/premise` edits (168), silhouette only | 69% | 23% | 38% |
| same edits, silhouette + depth | **81%** | 16% | 22% |
| same edits, VLM judge (as run) | 64% | 33% | 40% |

### VGGT depth quality (`analysis/`, GT used for diagnosis only)

Distance of VGGT's back-projected points to the GT surface after the best similarity fit (unit
radius): good cameras 0.016 fused (0.008 per view, p90 0.053); wrong cameras 0.024 per view but
0.122 fused — the depth is fine, the cameras place the views inconsistently.

### Dev-part pilot (`pilot/`)

797 (bad cameras) handed over as designed; 7186 (good cameras) gated with depth: 0.911 vs old gate
0.964 vs judge 0.675 (one part each, not evidence either way).

## Caveats

- Exploratory: the hand-over rule and the 0.06 tolerance were fixed after the pre-registered
  results were in; the tolerance was checked against the eval parts' depth error as well as dev 7186.
- Not significant against the judge loop or the one-shot.
- Scripts in `scripts/` were run from a scratch directory; paths at their top need adjusting.
