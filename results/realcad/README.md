# RealCAD evaluation (runs/*_rc_*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

## image-only (VGGT cameras + depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cadrille (photos, one-shot; cadrille/results) | – | 48 | – | – | – | 0.119 | – | – | 0 | – | – | – |
| rc_img/geo | final | 48 | 0.545 [0.471, 0.616] | 0.606 | 0.102 | 0.352 | 0.0026 | 0.5844 | 0.0 | 0 | 0.63 | 18.4 |
| rc_img/geo | init | 48 | 0.592 [0.532, 0.649] | 0.627 | 0.059 | 0.441 | 0.0025 | 0.3995 | 0.0 | 0 | 0.11 | – |
| rc_img/geo | round0 | 48 | 0.522 [0.448, 0.597] | 0.584 | 0.095 | 0.392 | 0.0024 | 0.5284 | 0.0 | 0 | 0.11 | – |
| rc_img/premise | final | 48 | 0.580 [0.519, 0.640] | 0.558 | 0.096 | 0.427 | 0.0021 | 0.6672 | 0.0 | 1 | 0.51 | 15.7 |
| rc_img/premise | init | 48 | 0.592 [0.532, 0.649] | 0.627 | 0.059 | 0.441 | 0.0025 | 0.3995 | 0.0 | 0 | 0.11 | – |
| rc_img/premise | round0 | 48 | 0.522 [0.448, 0.597] | 0.584 | 0.095 | 0.392 | 0.0024 | 0.5284 | 0.0 | 0 | 0.11 | – |

## oracle (GT-fit cameras + GT depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rc_cam/geo | final | 48 | 0.697 [0.610, 0.774] | 0.789 | 0.639 | 0.660 | 0.0009 | 0.0012 | 0.0 | 5 | 0.42 | 12.6 |
| rc_cam/geo | init | 48 | 0.610 [0.534, 0.681] | 0.715 | 0.173 | 0.504 | 0.0015 | 0.0349 | 0.0 | 5 | 0.08 | – |
| rc_cam/geo | round0 | 48 | 0.614 [0.532, 0.689] | 0.656 | 0.529 | 0.563 | 0.0013 | 0.0028 | 0.0 | 5 | 0.08 | – |
| rc_cam/premise | final | 48 | 0.676 [0.588, 0.756] | 0.769 | 0.605 | 0.636 | 0.0010 | 0.0015 | 0.0 | 6 | 0.39 | 12.3 |
| rc_cam/premise | init | 48 | 0.610 [0.534, 0.681] | 0.715 | 0.173 | 0.504 | 0.0015 | 0.0349 | 0.0 | 5 | 0.08 | – |
| rc_cam/premise | round0 | 48 | 0.614 [0.532, 0.689] | 0.656 | 0.529 | 0.563 | 0.0013 | 0.0028 | 0.0 | 5 | 0.08 | – |

## Pre-registered primary comparisons (Holm over the aln tests)

| comparison | Δ | metric | n | mean Δ [95% CI] | W / T / L | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|
| H1 loop gain, image-only | rc_img/geo final − rc_img/geo round0 | iou_aln | 48 | +0.022 [-0.028, +0.076] | 22 / 9 / 17 | 0.485 | 0.485 |
| H1 loop gain, image-only | rc_img/geo final − rc_img/geo round0 | iou_reg | 44 | +0.007 [-0.003, +0.017] | 8 / 32 / 4 | 0.221 | – |
| H2 measured gate vs VLM judge, image-only | rc_img/geo final − rc_img/premise final | iou_aln | 48 | -0.035 [-0.094, +0.028] | 19 / 0 / 29 | 0.126 | 0.252 |
| H2 measured gate vs VLM judge, image-only | rc_img/geo final − rc_img/premise final | iou_reg | 44 | +0.007 [-0.003, +0.017] | 9 / 30 / 5 | 0.177 | – |

## Secondary comparisons (no correction)

| comparison | Δ | metric | n | mean Δ [95% CI] | W / T / L | Wilcoxon p | Holm p |
|---|---|---|---|---|---|---|---|
| loop vs Gemini one-shot, image-only | rc_img/geo final − rc_img/geo init | iou_aln | 48 | -0.047 [-0.108, +0.012] | 21 / 2 / 25 | 0.307 | – |
| loop vs Gemini one-shot, image-only | rc_img/geo final − rc_img/geo init | iou_reg | 44 | +0.043 [+0.007, +0.087] | 9 / 29 / 6 | 0.136 | – |
| VLM-judge loop gain, image-only | rc_img/premise final − rc_img/premise round0 | iou_aln | 48 | +0.058 [-0.002, +0.117] | 26 / 7 / 15 | 0.036 | – |
| VLM-judge loop gain, image-only | rc_img/premise final − rc_img/premise round0 | iou_reg | 44 | +0.000 [-0.003, +0.004] | 6 / 34 / 4 | 0.776 | – |
| H3 oracle vs estimated cameras+depth | rc_cam/geo final − rc_img/geo final | iou_aln | 48 | +0.152 [+0.041, +0.253] | 34 / 0 / 14 | 0.001 | – |
| H3 oracle vs estimated cameras+depth | rc_cam/geo final − rc_img/geo final | iou_reg | 44 | +0.532 [+0.422, +0.636] | 38 / 3 / 3 | 0.000 | – |
| loop gain, oracle | rc_cam/geo final − rc_cam/geo round0 | iou_aln | 48 | +0.083 [+0.049, +0.119] | 28 / 14 / 6 | 0.000 | – |
| loop gain, oracle | rc_cam/geo final − rc_cam/geo round0 | iou_reg | 48 | +0.110 [+0.059, +0.173] | 27 / 16 / 5 | 0.000 | – |
| measured gate vs VLM judge, oracle | rc_cam/geo final − rc_cam/premise final | iou_aln | 48 | +0.021 [-0.018, +0.068] | 19 / 14 / 15 | 0.606 | – |
| measured gate vs VLM judge, oracle | rc_cam/geo final − rc_cam/premise final | iou_reg | 48 | +0.034 [-0.001, +0.078] | 19 / 12 / 17 | 0.315 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| rc_cam/geo | VGGT inconsistent_views | 18 | 0.624 | 0.581 | +0.043 |
| rc_cam/geo | VGGT ok | 25 | 0.719 | 0.609 | +0.110 |
| rc_cam/geo | VGGT symmetric_or_single_view | 5 | 0.848 | 0.763 | +0.085 |
| rc_cam/geo | camera class 1 view (uses GT) | 1 | 0.924 | 0.924 | +0.000 |
| rc_cam/geo | camera class aliased (uses GT) | 15 | 0.860 | 0.733 | +0.127 |
| rc_cam/geo | camera class good (uses GT) | 14 | 0.634 | 0.543 | +0.092 |
| rc_cam/geo | camera class wrong (uses GT) | 18 | 0.597 | 0.553 | +0.043 |
| rc_cam/geo | cameras < 25 deg apart | 26 | 0.714 | 0.622 | +0.092 |
| rc_cam/geo | cameras ≥ 25 deg apart | 22 | 0.676 | 0.605 | +0.071 |
| rc_cam/geo | gt95 subset | 30 | 0.719 | 0.625 | +0.094 |
| rc_cam/geo | outside gt95 | 18 | 0.660 | 0.597 | +0.063 |
| rc_cam/geo | start box depth | 1 | 0.924 | 0.924 | +0.000 |
| rc_cam/geo | start box hull | 47 | 0.692 | 0.608 | +0.084 |
| rc_cam/premise | VGGT inconsistent_views | 18 | 0.630 | 0.581 | +0.049 |
| rc_cam/premise | VGGT ok | 25 | 0.677 | 0.609 | +0.068 |
| rc_cam/premise | VGGT symmetric_or_single_view | 5 | 0.832 | 0.763 | +0.068 |
| rc_cam/premise | camera class 1 view (uses GT) | 1 | 0.922 | 0.924 | -0.001 |
| rc_cam/premise | camera class aliased (uses GT) | 15 | 0.819 | 0.733 | +0.085 |
| rc_cam/premise | camera class good (uses GT) | 14 | 0.635 | 0.543 | +0.092 |
| rc_cam/premise | camera class wrong (uses GT) | 18 | 0.574 | 0.553 | +0.021 |
| rc_cam/premise | cameras < 25 deg apart | 26 | 0.678 | 0.622 | +0.055 |
| rc_cam/premise | cameras ≥ 25 deg apart | 22 | 0.673 | 0.605 | +0.068 |
| rc_cam/premise | gt95 subset | 30 | 0.709 | 0.625 | +0.084 |
| rc_cam/premise | outside gt95 | 18 | 0.620 | 0.597 | +0.023 |
| rc_cam/premise | start box depth | 1 | 0.922 | 0.924 | -0.001 |
| rc_cam/premise | start box hull | 47 | 0.670 | 0.608 | +0.063 |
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
| rc_img/premise | VGGT inconsistent_views | 18 | 0.535 | 0.439 | +0.096 |
| rc_img/premise | VGGT ok | 25 | 0.582 | 0.538 | +0.044 |
| rc_img/premise | VGGT symmetric_or_single_view | 5 | 0.732 | 0.742 | -0.010 |
| rc_img/premise | camera class 1 view (uses GT) | 1 | 0.527 | 0.526 | +0.001 |
| rc_img/premise | camera class aliased (uses GT) | 15 | 0.711 | 0.654 | +0.057 |
| rc_img/premise | camera class good (uses GT) | 14 | 0.555 | 0.556 | -0.001 |
| rc_img/premise | camera class wrong (uses GT) | 18 | 0.494 | 0.387 | +0.107 |
| rc_img/premise | cameras < 25 deg apart | 26 | 0.571 | 0.494 | +0.077 |
| rc_img/premise | cameras ≥ 25 deg apart | 22 | 0.591 | 0.556 | +0.035 |
| rc_img/premise | gt95 subset | 30 | 0.569 | 0.520 | +0.050 |
| rc_img/premise | outside gt95 | 18 | 0.598 | 0.527 | +0.071 |
| rc_img/premise | start box depth | 14 | 0.468 | 0.344 | +0.124 |
| rc_img/premise | start box hull | 34 | 0.626 | 0.596 | +0.030 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| rc_cam/geo | v1 | 48 | 0.697 | 0.614 | 0.610 | 0.697 | 0.697 | 0 |
| rc_cam/geo | v2 | 48 | 0.697 | 0.614 | 0.610 | 0.697 | 0.697 | 0 |
| rc_cam/premise | v1 | 48 | 0.676 | 0.614 | 0.610 | 0.676 | 0.676 | 0 |
| rc_cam/premise | v2 | 48 | 0.676 | 0.614 | 0.610 | 0.676 | 0.676 | 0 |
| rc_img/geo | v1 | 48 | 0.545 | 0.522 | 0.592 | 0.550 | 0.584 | 24 |
| rc_img/geo | v2 | 48 | 0.545 | 0.522 | 0.592 | 0.522 | 0.596 | 33 |
| rc_img/premise | v1 | 48 | 0.580 | 0.522 | 0.592 | 0.545 | 0.579 | 24 |
| rc_img/premise | v2 | 48 | 0.580 | 0.522 | 0.592 | 0.522 | 0.596 | 33 |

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
