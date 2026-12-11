# RealCAD with GT poses and predicted depth (2026-11-30)

The setting between the two in `results/realcad`: the **GT-fit cameras** of `test50_gt` (as `rc_cam`), the **SAM 3
masks**, and **depth predicted from the photos** (MapAnything given the cameras, or VGGT) instead of GT depth.
Gemini writes round 0 (no cadrille). Exploratory; one run per configuration, so read per-part differences as noisy.

## Inputs (data/README.md, "RealCAD GT poses with predicted depth")

| split | parts | depth |
|---|---|---|
| `test50_gt_mapanything_hullscaled` (and the `test50_gt95_` subset) | 50 (32) | MapAnything, rescaled once per part from the masks' visual hull (`data/hull_scale_depth.py`) |
| `test50_gt_vggtdepth` (and the `test50_gt95_` subset) | 50 (32) | VGGT's own, raw (`data/vggt_depth_split.py`) |
| `test50_gt_mapanything_masked` | 50 | MapAnything, raw: do not use with the depth gate (below) |

**Rescale MapAnything's depth before running.** `--depth-align scale_shift` fits the target depth per view as
gain x target + shift but only accepts a gain in [0.25, 4] (`compare.py`); otherwise it keeps the shift alone. Raw
MapAnything depth is 3.4x the cameras' scale (median; up to 70x), so 87 of 195 views fell back and the gate compared
a stretched relief. After the hull rescale every view is 0.73-1.19x (VGGT's raw depth: 0.25-1.57x).
A run on raw MapAnything depth with the depth gate (`runs/2026-11-30_gtposes_ma_signed_*`, 8 parts, 0.768) had
depth gain 1 on 7 of 8 parts and is not reported as a depth-gate result.

## Paired test: residual images, and the depth source (8 parts)

Parts: `parts8.txt` (8 of the 30 `test50_gt95` eval parts; the 2026-11-27 pilot set). Every run starts from the
same Gemini round-0 program per part (`init_r0/`, `--init`), so the differences come from the loop.
Common flags: `--arm geo --mask-fit --bbox-from masks --depth-align scale_shift --no-weights --rounds 6`, gate on
silhouette + depth (the team's current gate), Gemini 3.8 Flash, `VERTEX_THINKING_LEVEL=medium`.

| run | depth | residual images | targets |
|---|---|---|---|
| A `pair_ma_signed` | MapAnything, hull-rescaled | signed | `realcad_test50_gt95_mapanything_hullscaled` |
| B `pair_ma_split` | MapAnything, hull-rescaled | split (default) | same |
| C `pair_vggt_signed` | VGGT, raw | signed | `realcad_test50_gt95_vggtdepth` |

Scores: `realcad_eval.py` (`paired/realcad_eval.csv`, `paired/README.md`). `reg` = 3D IoU in the target (CAD) frame,
`aln` = after a similarity alignment (the primary score in `results/realcad`).

| part | round 0 | A reg | B reg | C reg | A aln | B aln | C aln |
|---|---|---|---|---|---|---|---|
| 00015400 | 0.657 | 0.832 | 0.789 | **0.872** | 0.838 | 0.798 | **0.882** |
| 00016307 | 0.528 | 0.647 | **0.660** | 0.657 | 0.951 | **0.956** | 0.898 |
| 00017284 | 0.664 | 0.845 | **0.875** | 0.873 | 0.854 | 0.854 | **0.861** |
| 00020942 | 0.217 | 0.292 | 0.458 | **0.545** | 0.358 | **0.525** | **0.525** |
| 00050635 | 0.910 | 0.910 | 0.910 | 0.910 | 0.913 | 0.913 | 0.913 |
| 00051954 | 0.737 | 0.898 | 0.938 | **0.957** | 0.907 | 0.954 | **0.977** |
| 00094071 | 0.851 | 0.851 | 0.851 | **0.885** | 0.860 | 0.860 | **0.890** |
| 00103629 | 0.718 | **0.920** | 0.917 | (0.050) | **0.933** | 0.930 | (0.935) |
| **mean, 8 parts** | 0.660 | 0.774 | 0.800 | – | 0.827 | 0.849 | – |
| **mean, 7 (no 00103629)** | 0.652 | 0.753 | 0.783 | **0.814** | 0.812 | 0.837 | **0.850** |
| model cost (8 / 7 parts) | | $2.32 / $2.02 | $2.59 / $2.10 | – / $1.97 | | | |

| comparison | parts | mean Δ reg | median | W / T / L (|Δ| ≤ 0.005 = tie) | mean Δ aln |
|---|---|---|---|---|---|
| B split − A signed | 8 | +0.025 | +0.007 | 4 / 3 / 1 | +0.022 |
| C VGGT − A MapAnything | 7 | +0.061 | +0.034 | 6 / 1 / 0 | +0.038 |

- **Signed vs split:** no sign that the signed images help; split is level or ahead on 7 of 8, but most of the mean
  is one part (00020942, +0.166), so this is not evidence either way at n = 8.
- **VGGT vs MapAnything (GT cameras):** VGGT's raw depth is ahead on 6 of 7 and behind on none. Both are within
  0.25-4x of the cameras' scale; VGGT's relief may simply be closer to the part's. One run each.
- **00103629 is out of the VGGT comparison:** VGGT has depth for 1 of its 4 photos and the target keeps only views
  with depth, so the VGGT run had one view (start box from depth, gate on one view): the shape is right
  (aln 0.935) but placed wrong (reg 0.050).
- **00020942, run A** first failed to build its start (OpenBLAS out of memory with 12 runs in parallel) and was
  rerun alone from the same start (`runs/2026-11-30_pair_ma_signed_part5`; `realcad_eval.py` takes the later run).
- **00050635:** no edit was kept in any run.

For context (not paired, other round-0 programs): the team's GT-pose runs with **GT depth** on the same 8 parts
score reg 0.772 (`rc_camdepth/geo`, silhouette + depth gate) and 0.756 (`rc_cam/geo`, silhouette gate).

## Reproduce

```sh
# 1. targets (data/generated is not in git; the splits are)
python data/realcad_targets.py --split data/realcad/test50_gt95_mapanything_hullscaled
python data/realcad_targets.py --split data/realcad/test50_gt95_vggtdepth
# 2. one run (A); B: --residual-view split; C: the vggtdepth targets
T=data/generated/targets/realcad_test50_gt95_mapanything_hullscaled
python refine.py $(sed "s#^#$T/#" results/realcad_gtposes/parts8.txt) --arm geo \
    --init results/realcad_gtposes/init_r0 --mask-fit --bbox-from masks --depth-align scale_shift \
    --no-weights --rounds 6 --model gemini-3.8-flash --residual-view signed --name pair_ma_signed
# 3. score
python realcad_eval.py --glob 'runs/*_pair_*' --parts results/realcad_gtposes/parts8.txt --out <dir>
```

- `.env`: `VERTEX_MODEL=gemini-3.8-flash`, `VERTEX_THINKING_LEVEL=medium` (it changes behaviour and cost).
- Without `--init`, Gemini writes a new round 0 and per-part scores move a lot (00020942: 0.507 and 0.224 in two
  earlier runs from different starts).
- Windows: run Python with `-X utf8` on older checkouts (fixed here: `report.py` writes UTF-8).
- Running many parts in parallel: keep it to a few processes per machine (OpenBLAS ran out of memory at 12).
- Other parts or all 50: use the `test50_gt_*` splits (`--ids` on `realcad_targets.py`), and score against
  `--parts data/realcad/test50_eval.txt`.

Making the depth again (only needed for new parts): `data/mapanything_bundle.py --split data/realcad/test50_gt
--ids ...`, run `data/notebooks/mapanything_kaggle.ipynb` on a GPU, `data/mapanything_import.py <zip> --variant masked
--split data/realcad/test50_gt --out <split>`, build its targets, then `data/hull_scale_depth.py`.
