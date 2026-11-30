# RealCAD evaluation (runs/*_rc_camdepth_*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

## oracle (GT-fit cameras + GT depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc_camdepth/geo | final | 48 | 0.677 [0.580, 0.764] | 0.810 | 0.633 | 0.638 | 0.0009 | 0.0012 | 0.0 | 7 | 0.35 | 11.6 |
| rc_camdepth/geo | init | 48 | 0.610 [0.534, 0.680] | 0.715 | 0.173 | 0.504 | 0.0015 | 0.0349 | 0.0 | 5 | 0.00 | – |
| rc_camdepth/geo | round0 | 48 | 0.622 [0.540, 0.698] | 0.668 | 0.529 | 0.570 | 0.0013 | 0.0027 | 0.0 | 5 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| rc_camdepth/geo | VGGT inconsistent_views | 18 | 0.603 | 0.571 | +0.032 |
| rc_camdepth/geo | VGGT ok | 25 | 0.676 | 0.632 | +0.044 |
| rc_camdepth/geo | VGGT symmetric_or_single_view | 5 | 0.942 | 0.753 | +0.188 |
| rc_camdepth/geo | camera class 1 view (uses GT) | 1 | 0.914 | 0.914 | -0.000 |
| rc_camdepth/geo | camera class aliased (uses GT) | 15 | 0.825 | 0.733 | +0.093 |
| rc_camdepth/geo | camera class good (uses GT) | 14 | 0.668 | 0.568 | +0.099 |
| rc_camdepth/geo | camera class wrong (uses GT) | 18 | 0.547 | 0.555 | -0.008 |
| rc_camdepth/geo | cameras < 25 deg apart | 26 | 0.666 | 0.620 | +0.045 |
| rc_camdepth/geo | cameras ≥ 25 deg apart | 22 | 0.689 | 0.624 | +0.066 |
| rc_camdepth/geo | gt95 subset | 30 | 0.750 | 0.634 | +0.116 |
| rc_camdepth/geo | outside gt95 | 18 | 0.554 | 0.601 | -0.046 |
| rc_camdepth/geo | start box depth | 1 | 0.914 | 0.914 | -0.000 |
| rc_camdepth/geo | start box hull | 47 | 0.672 | 0.616 | +0.056 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| rc_camdepth/geo | v1 | 48 | 0.677 | 0.622 | 0.610 | 0.677 | 0.677 | 0 |
| rc_camdepth/geo | v2 | 48 | 0.677 | 0.622 | 0.610 | 0.677 | 0.677 | 0 |

## Published numbers on the same dataset (not head-to-head)

OpenRealCAD Table 3, real-domain test: their 30 % test split of the same 392 printed parts (not released; we use test50, a different subset), methods trained on DeepCAD renders plus the other 70 % of these real photos; ours uses none of them. Same Chamfer convention as our `orc` columns (DeepCAD's evaluate_ae_cd.py); their models predict in the canonical frame, so compare with `orc mCD reg` for the oracle setting and with `orc mCD aln` otherwise (stated alignment).

| method | mCD ↓ | IR % ↓ |
|---|---|---|
| DeepCAD* (DINOv3 encoder) | 0.293 | 15.38 |
| Img2CAD† | 0.302 | 30.77 |
| CADCrafter† (no DPO) | 0.309 | 17.09 |
| RealCAD (Sun et al.) | 0.308 | 48.72 |

cadrille on these 48 parts (same photos, eval_realcad protocol = our `cad` column): IoU aligned 0.119, raw 0.094.

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 41 parts
