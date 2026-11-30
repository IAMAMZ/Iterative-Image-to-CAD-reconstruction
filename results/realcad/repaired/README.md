# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_rc_*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## image-only (VGGT cameras + depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cadrille (photos, one-shot; cadrille/results) | – | 48 | – | – | – | 0.119 | – | – | 0 | – | – | – |
| rc_img/geo | final | 48 | 0.545 [0.471, 0.616] | 0.606 | 0.102 | 0.352 | 0.0026 | 0.5844 | 0.0 | 0 | 0.63 | 18.4 |
| rc_img/geo | init | 48 | 0.592 [0.532, 0.649] | 0.627 | 0.059 | 0.441 | 0.0025 | 0.3995 | 0.0 | 0 | 0.11 | – |
| rc_img/geo | round0 | 48 | 0.522 [0.448, 0.597] | 0.584 | 0.095 | 0.392 | 0.0024 | 0.5284 | 0.0 | 0 | 0.11 | – |
| rc_img/premise | final | 48 | 0.595 [0.540, 0.652] | 0.575 | 0.096 | 0.439 | 0.0021 | 0.6672 | 0.0 | 0 | 0.51 | 15.7 |
| rc_img/premise | init | 48 | 0.592 [0.532, 0.649] | 0.627 | 0.059 | 0.441 | 0.0025 | 0.3995 | 0.0 | 0 | 0.11 | – |
| rc_img/premise | round0 | 48 | 0.522 [0.448, 0.597] | 0.584 | 0.095 | 0.392 | 0.0024 | 0.5284 | 0.0 | 0 | 0.11 | – |

## oracle (GT-fit cameras + GT depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc_cam/geo | final | 48 | 0.781 [0.731, 0.826] | 0.802 | 0.720 | 0.743 | 0.0009 | 0.0012 | 0.0 | 0 | 0.42 | 12.6 |
| rc_cam/geo | init | 48 | 0.672 [0.622, 0.719] | 0.720 | 0.194 | 0.555 | 0.0015 | 0.0349 | 0.0 | 0 | 0.08 | – |
| rc_cam/geo | round0 | 48 | 0.689 [0.634, 0.741] | 0.727 | 0.591 | 0.628 | 0.0013 | 0.0028 | 0.0 | 0 | 0.08 | – |
| rc_cam/premise | final | 48 | 0.772 [0.727, 0.815] | 0.783 | 0.697 | 0.731 | 0.0011 | 0.0015 | 0.0 | 0 | 0.39 | 12.3 |
| rc_cam/premise | init | 48 | 0.672 [0.622, 0.719] | 0.720 | 0.194 | 0.555 | 0.0015 | 0.0349 | 0.0 | 0 | 0.08 | – |
| rc_cam/premise | round0 | 48 | 0.689 [0.634, 0.741] | 0.727 | 0.591 | 0.628 | 0.0013 | 0.0028 | 0.0 | 0 | 0.08 | – |

## Pre-registered primary comparisons (Holm over the aln tests)

| comparison | Δ | metric | n | mean Δ [95% CI] | W / T / L | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|
| H1 loop gain, image-only | rc_img/geo final − rc_img/geo round0 | iou_aln | 48 | +0.022 [-0.028, +0.076] | 22 / 9 / 17 | 0.485 | 0.485 |
| H1 loop gain, image-only | rc_img/geo final − rc_img/geo round0 | iou_reg | 44 | +0.007 [-0.003, +0.017] | 8 / 32 / 4 | 0.221 | – |
| H2 measured gate vs VLM judge, image-only | rc_img/geo final − rc_img/premise final | iou_aln | 48 | -0.050 [-0.101, -0.000] | 19 / 0 / 29 | 0.070 | 0.140 |
| H2 measured gate vs VLM judge, image-only | rc_img/geo final − rc_img/premise final | iou_reg | 44 | +0.007 [-0.003, +0.017] | 9 / 30 / 5 | 0.177 | – |

## Secondary comparisons (no correction)

| comparison | Δ | metric | n | mean Δ [95% CI] | W / T / L | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|
| loop vs Gemini one-shot, image-only | rc_img/geo final − rc_img/geo init | iou_aln | 48 | -0.047 [-0.108, +0.012] | 21 / 2 / 25 | 0.307 | – |
| loop vs Gemini one-shot, image-only | rc_img/geo final − rc_img/geo init | iou_reg | 44 | +0.043 [+0.007, +0.087] | 9 / 29 / 6 | 0.136 | – |
| VLM-judge loop gain, image-only | rc_img/premise final − rc_img/premise round0 | iou_aln | 48 | +0.073 [+0.025, +0.125] | 27 / 7 / 14 | 0.014 | – |
| VLM-judge loop gain, image-only | rc_img/premise final − rc_img/premise round0 | iou_reg | 44 | +0.000 [-0.003, +0.004] | 6 / 34 / 4 | 0.776 | – |
| H3 oracle vs estimated cameras+depth | rc_cam/geo final − rc_img/geo final | iou_aln | 48 | +0.236 [+0.160, +0.312] | 37 / 0 / 11 | 0.000 | – |
| H3 oracle vs estimated cameras+depth | rc_cam/geo final − rc_img/geo final | iou_reg | 44 | +0.620 [+0.534, +0.700] | 43 / 0 / 1 | 0.000 | – |
| loop gain, oracle | rc_cam/geo final − rc_cam/geo round0 | iou_aln | 48 | +0.091 [+0.055, +0.131] | 30 / 10 / 8 | 0.000 | – |
| loop gain, oracle | rc_cam/geo final − rc_cam/geo round0 | iou_reg | 48 | +0.129 [+0.074, +0.193] | 31 / 12 / 5 | 0.000 | – |
| measured gate vs VLM judge, oracle | rc_cam/geo final − rc_cam/premise final | iou_aln | 48 | +0.008 [-0.022, +0.039] | 23 / 9 / 16 | 0.536 | – |
| measured gate vs VLM judge, oracle | rc_cam/geo final − rc_cam/premise final | iou_reg | 48 | +0.023 [-0.002, +0.048] | 23 / 7 / 18 | 0.212 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| rc_cam/geo | VGGT inconsistent_views | 18 | 0.802 | 0.735 | +0.067 |
| rc_cam/geo | VGGT ok | 25 | 0.751 | 0.641 | +0.110 |
| rc_cam/geo | VGGT symmetric_or_single_view | 5 | 0.848 | 0.763 | +0.085 |
| rc_cam/geo | camera class 1 view (uses GT) | 1 | 0.924 | 0.924 | +0.000 |
| rc_cam/geo | camera class aliased (uses GT) | 15 | 0.860 | 0.733 | +0.127 |
| rc_cam/geo | camera class good (uses GT) | 14 | 0.692 | 0.601 | +0.092 |
| rc_cam/geo | camera class wrong (uses GT) | 18 | 0.775 | 0.708 | +0.067 |
| rc_cam/geo | cameras < 25 deg apart | 26 | 0.811 | 0.702 | +0.109 |
| rc_cam/geo | cameras ≥ 25 deg apart | 22 | 0.745 | 0.674 | +0.071 |
| rc_cam/geo | gt95 subset | 30 | 0.768 | 0.676 | +0.092 |
| rc_cam/geo | outside gt95 | 18 | 0.801 | 0.711 | +0.090 |
| rc_cam/geo | start box depth | 1 | 0.924 | 0.924 | +0.000 |
| rc_cam/geo | start box hull | 47 | 0.778 | 0.684 | +0.093 |
| rc_cam/premise | VGGT inconsistent_views | 18 | 0.807 | 0.735 | +0.071 |
| rc_cam/premise | VGGT ok | 25 | 0.736 | 0.641 | +0.095 |
| rc_cam/premise | VGGT symmetric_or_single_view | 5 | 0.832 | 0.763 | +0.068 |
| rc_cam/premise | camera class 1 view (uses GT) | 1 | 0.922 | 0.924 | -0.001 |
| rc_cam/premise | camera class aliased (uses GT) | 15 | 0.819 | 0.733 | +0.085 |
| rc_cam/premise | camera class good (uses GT) | 14 | 0.691 | 0.601 | +0.090 |
| rc_cam/premise | camera class wrong (uses GT) | 18 | 0.789 | 0.708 | +0.081 |
| rc_cam/premise | cameras < 25 deg apart | 26 | 0.798 | 0.702 | +0.096 |
| rc_cam/premise | cameras ≥ 25 deg apart | 22 | 0.742 | 0.674 | +0.068 |
| rc_cam/premise | gt95 subset | 30 | 0.757 | 0.676 | +0.081 |
| rc_cam/premise | outside gt95 | 18 | 0.798 | 0.711 | +0.087 |
| rc_cam/premise | start box depth | 1 | 0.922 | 0.924 | -0.001 |
| rc_cam/premise | start box hull | 47 | 0.769 | 0.684 | +0.085 |
| rc_img/geo | VGGT inconsistent_views | 18 | 0.404 | 0.439 | -0.035 |
| rc_img/geo | VGGT ok | 25 | 0.604 | 0.538 | +0.066 |
| rc_img/geo | VGGT symmetric_or_single_view | 5 | 0.755 | 0.742 | +0.013 |
| rc_img/geo | camera class 1 view (uses GT) | 1 | 0.669 | 0.526 | +0.142 |
| rc_img/geo | camera class aliased (uses GT) | 15 | 0.673 | 0.654 | +0.019 |
| rc_img/geo | camera class good (uses GT) | 14 | 0.556 | 0.556 | -0.000 |
| rc_img/geo | camera class wrong (uses GT) | 18 | 0.422 | 0.387 | +0.036 |
| rc_img/geo | cameras < 25 deg apart | 26 | 0.550 | 0.494 | +0.056 |
| rc_img/geo | cameras ≥ 25 deg apart | 22 | 0.539 | 0.556 | -0.017 |
| rc_img/geo | gt95 subset | 30 | 0.551 | 0.520 | +0.031 |
| rc_img/geo | outside gt95 | 18 | 0.534 | 0.527 | +0.007 |
| rc_img/geo | start box depth | 14 | 0.322 | 0.344 | -0.022 |
| rc_img/geo | start box hull | 34 | 0.636 | 0.596 | +0.041 |
| rc_img/premise | VGGT inconsistent_views | 18 | 0.576 | 0.439 | +0.136 |
| rc_img/premise | VGGT ok | 25 | 0.582 | 0.538 | +0.044 |
| rc_img/premise | VGGT symmetric_or_single_view | 5 | 0.732 | 0.742 | -0.010 |
| rc_img/premise | camera class 1 view (uses GT) | 1 | 0.527 | 0.526 | +0.001 |
| rc_img/premise | camera class aliased (uses GT) | 15 | 0.711 | 0.654 | +0.057 |
| rc_img/premise | camera class good (uses GT) | 14 | 0.555 | 0.556 | -0.001 |
| rc_img/premise | camera class wrong (uses GT) | 18 | 0.534 | 0.387 | +0.148 |
| rc_img/premise | cameras < 25 deg apart | 26 | 0.599 | 0.494 | +0.105 |
| rc_img/premise | cameras ≥ 25 deg apart | 22 | 0.591 | 0.556 | +0.035 |
| rc_img/premise | gt95 subset | 30 | 0.594 | 0.520 | +0.074 |
| rc_img/premise | outside gt95 | 18 | 0.598 | 0.527 | +0.071 |
| rc_img/premise | start box depth | 14 | 0.468 | 0.344 | +0.124 |
| rc_img/premise | start box hull | 34 | 0.647 | 0.596 | +0.052 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| rc_cam/geo | v1 | 48 | 0.781 | 0.689 | 0.672 | 0.781 | 0.781 | 0 |
| rc_cam/geo | v2 | 48 | 0.781 | 0.689 | 0.672 | 0.781 | 0.781 | 0 |
| rc_cam/premise | v1 | 48 | 0.772 | 0.689 | 0.672 | 0.772 | 0.772 | 0 |
| rc_cam/premise | v2 | 48 | 0.772 | 0.689 | 0.672 | 0.772 | 0.772 | 0 |
| rc_img/geo | v1 | 48 | 0.545 | 0.522 | 0.592 | 0.550 | 0.584 | 24 |
| rc_img/geo | v2 | 48 | 0.545 | 0.522 | 0.592 | 0.522 | 0.596 | 33 |
| rc_img/premise | v1 | 48 | 0.595 | 0.522 | 0.592 | 0.545 | 0.579 | 24 |
| rc_img/premise | v2 | 48 | 0.595 | 0.522 | 0.592 | 0.522 | 0.596 | 33 |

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

32 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|
| rc_img/premise | final | 00014960 | 0.732 | dropped 8 zero-area faces |
| rc_cam/geo | init | 00011604 | 0.653 | dropped 2 zero-area faces |
| rc_cam/geo | round0 | 00011604 | 0.889 | dropped 2 zero-area faces |
| rc_cam/geo | final | 00011604 | 0.923 | dropped 2 zero-area faces |
| rc_cam/premise | init | 00011604 | 0.653 | dropped 2 zero-area faces |
| rc_cam/premise | round0 | 00011604 | 0.889 | dropped 2 zero-area faces |
| rc_cam/premise | final | 00011604 | 0.869 | dropped 2 zero-area faces |
| rc_cam/geo | init | 00014960 | 0.815 | dropped 8 zero-area faces |
| rc_cam/geo | round0 | 00014960 | 0.740 | dropped 8 zero-area faces |
| rc_cam/geo | final | 00014960 | 0.669 | dropped 10 zero-area faces |
| rc_cam/premise | init | 00014960 | 0.815 | dropped 8 zero-area faces |
| rc_cam/premise | round0 | 00014960 | 0.740 | dropped 8 zero-area faces |
| rc_cam/premise | final | 00014960 | 0.664 | dropped 8 zero-area faces |
| rc_cam/geo | init | 00016271 | 0.246 | dropped 12 zero-area faces |
| rc_cam/geo | round0 | 00016271 | 0.441 | dropped 12 zero-area faces |
| rc_cam/geo | final | 00016271 | 0.916 | dropped 14 zero-area faces |
| rc_cam/premise | init | 00016271 | 0.246 | dropped 12 zero-area faces |
| rc_cam/premise | round0 | 00016271 | 0.441 | dropped 12 zero-area faces |
| rc_cam/premise | final | 00016271 | 0.909 | dropped 14 zero-area faces |
| rc_cam/geo | init | 00017637 | 0.540 | dropped 12 zero-area faces |
| rc_cam/geo | round0 | 00017637 | 0.806 | dropped 12 zero-area faces |
| rc_cam/geo | final | 00017637 | 0.806 | dropped 12 zero-area faces |
| rc_cam/premise | init | 00017637 | 0.540 | dropped 12 zero-area faces |
| rc_cam/premise | round0 | 00017637 | 0.806 | dropped 12 zero-area faces |
| rc_cam/premise | final | 00017637 | 0.776 | dropped 12 zero-area faces |
| rc_cam/geo | init | 00045236 | 0.715 | dropped 4 zero-area faces |
| rc_cam/geo | round0 | 00045236 | 0.715 | dropped 4 zero-area faces |
| rc_cam/geo | final | 00045236 | 0.702 | dropped 4 zero-area faces |
| rc_cam/premise | init | 00045236 | 0.715 | dropped 4 zero-area faces |
| rc_cam/premise | round0 | 00045236 | 0.715 | dropped 4 zero-area faces |
| rc_cam/premise | final | 00045236 | 0.738 | dropped 4 zero-area faces |
| rc_cam/premise | final | 00052829 | 0.689 | dropped 0 zero-area faces; gave 1 touching sheet(s) their own copy of an edge |

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 116 parts
- rc_img/geo init 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/geo round0 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/geo final 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/geo init 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/geo round0 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/geo final 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/geo init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/geo round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/geo final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/geo init 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- rc_img/geo round0 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- rc_img/geo final 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- rc_img/premise init 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/premise round0 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/premise final 00026341: no target-frame scores (ValueError: degenerate camera registration (scale -0.000115; one camera, or VGGT cameras that only fit the GT on)
- rc_img/premise init 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/premise round0 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/premise final 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.00453; one camera, or VGGT cameras that only fit the GT one)
- rc_img/premise init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/premise round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/premise final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_img/premise init 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- rc_img/premise round0 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- rc_img/premise final 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
