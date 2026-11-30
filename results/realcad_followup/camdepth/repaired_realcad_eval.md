# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_rc_camdepth_*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## oracle (GT-fit cameras + GT depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc_camdepth/geo | final | 48 | 0.802 [0.750, 0.847] | 0.843 | 0.741 | 0.762 | 0.0009 | 0.0012 | 0.0 | 0 | 0.35 | 11.6 |
| rc_camdepth/geo | init | 48 | 0.671 [0.622, 0.719] | 0.720 | 0.194 | 0.555 | 0.0015 | 0.0349 | 0.0 | 0 | 0.00 | – |
| rc_camdepth/geo | round0 | 48 | 0.697 [0.642, 0.749] | 0.740 | 0.592 | 0.635 | 0.0013 | 0.0027 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| rc_camdepth/geo | VGGT inconsistent_views | 18 | 0.788 | 0.728 | +0.060 |
| rc_camdepth/geo | VGGT ok | 25 | 0.783 | 0.664 | +0.119 |
| rc_camdepth/geo | VGGT symmetric_or_single_view | 5 | 0.942 | 0.753 | +0.188 |
| rc_camdepth/geo | camera class 1 view (uses GT) | 1 | 0.914 | 0.914 | -0.000 |
| rc_camdepth/geo | camera class aliased (uses GT) | 15 | 0.883 | 0.733 | +0.150 |
| rc_camdepth/geo | camera class good (uses GT) | 14 | 0.736 | 0.626 | +0.110 |
| rc_camdepth/geo | camera class wrong (uses GT) | 18 | 0.779 | 0.712 | +0.067 |
| rc_camdepth/geo | cameras < 25 deg apart | 26 | 0.830 | 0.701 | +0.129 |
| rc_camdepth/geo | cameras ≥ 25 deg apart | 22 | 0.768 | 0.693 | +0.075 |
| rc_camdepth/geo | gt95 subset | 30 | 0.806 | 0.686 | +0.120 |
| rc_camdepth/geo | outside gt95 | 18 | 0.795 | 0.717 | +0.079 |
| rc_camdepth/geo | start box depth | 1 | 0.914 | 0.914 | -0.000 |
| rc_camdepth/geo | start box hull | 47 | 0.799 | 0.693 | +0.106 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| rc_camdepth/geo | v1 | 48 | 0.802 | 0.697 | 0.671 | 0.802 | 0.802 | 0 |
| rc_camdepth/geo | v2 | 48 | 0.802 | 0.697 | 0.671 | 0.802 | 0.802 | 0 |

## Published numbers on the same dataset (not head-to-head)

OpenRealCAD Table 3, real-domain test: their 30 % test split of the same 392 printed parts (not released; we use test50, a different subset), methods trained on DeepCAD renders plus the other 70 % of these real photos; ours uses none of them. Same Chamfer convention as our `orc` columns (DeepCAD's evaluate_ae_cd.py); their models predict in the canonical frame, so compare with `orc mCD reg` for the oracle setting and with `orc mCD aln` otherwise (stated alignment).

| method | mCD ↓ | IR % ↓ |
|---|---|---|
| DeepCAD* (DINOv3 encoder) | 0.293 | 15.38 |
| Img2CAD† | 0.302 | 30.77 |
| CADCrafter† (no DPO) | 0.309 | 17.09 |
| RealCAD (Sun et al.) | 0.308 | 48.72 |

cadrille on these 48 parts (same photos, eval_realcad protocol = our `cad` column): IoU aligned 0.119, raw 0.094.

## Repaired meshes

17 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|
| rc_camdepth/geo | init | 00011604 | 0.652 | dropped 2 zero-area faces |
| rc_camdepth/geo | round0 | 00011604 | 0.912 | dropped 2 zero-area faces |
| rc_camdepth/geo | final | 00011604 | 0.940 | dropped 2 zero-area faces |
| rc_camdepth/geo | init | 00014960 | 0.815 | dropped 8 zero-area faces |
| rc_camdepth/geo | round0 | 00014960 | 0.740 | dropped 8 zero-area faces |
| rc_camdepth/geo | final | 00014960 | 0.708 | dropped 8 zero-area faces |
| rc_camdepth/geo | init | 00016271 | 0.247 | dropped 12 zero-area faces |
| rc_camdepth/geo | round0 | 00016271 | 0.459 | dropped 12 zero-area faces |
| rc_camdepth/geo | final | 00016271 | 0.911 | dropped 14 zero-area faces |
| rc_camdepth/geo | init | 00017637 | 0.540 | dropped 12 zero-area faces |
| rc_camdepth/geo | round0 | 00017637 | 0.807 | dropped 12 zero-area faces |
| rc_camdepth/geo | final | 00017637 | 0.958 | dropped 12 zero-area faces |
| rc_camdepth/geo | final | 00026341 | 0.846 | dropped 4 zero-area faces |
| rc_camdepth/geo | init | 00045236 | 0.715 | dropped 4 zero-area faces |
| rc_camdepth/geo | round0 | 00045236 | 0.716 | dropped 4 zero-area faces |
| rc_camdepth/geo | final | 00045236 | 0.770 | dropped 8 zero-area faces |
| rc_camdepth/geo | final | 00068811 | 0.867 | dropped 8 zero-area faces |

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 41 parts
