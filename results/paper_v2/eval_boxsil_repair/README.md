# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_boxsil_part*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## realcad_test50_v2_pc

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| boxsil/geo | final | 48 | 0.702 [0.648, 0.751] | 0.734 | 0.042 | 0.636 | 0.0012 | 0.6314 | 2.1 | 0 | 0.36 | 76.7 |
| boxsil/geo | init | 48 | 0.668 [0.610, 0.723] | 0.707 | 0.048 | 0.587 | 0.0014 | 0.6535 | 2.1 | 0 | 0.00 | – |
| boxsil/geo | round0 | 48 | 0.668 [0.610, 0.723] | 0.707 | 0.048 | 0.587 | 0.0014 | 0.6535 | 2.1 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| boxsil/geo | VGGT inconsistent_views | 18 | 0.651 | 0.617 | +0.035 |
| boxsil/geo | VGGT ok | 25 | 0.720 | 0.688 | +0.033 |
| boxsil/geo | VGGT symmetric_or_single_view | 5 | 0.791 | 0.758 | +0.033 |
| boxsil/geo | camera class 1 view (uses GT) | 1 | 0.763 | 0.673 | +0.089 |
| boxsil/geo | camera class aliased (uses GT) | 15 | 0.780 | 0.766 | +0.014 |
| boxsil/geo | camera class good (uses GT) | 14 | 0.678 | 0.604 | +0.074 |
| boxsil/geo | camera class wrong (uses GT) | 18 | 0.652 | 0.636 | +0.016 |
| boxsil/geo | cameras < 25 deg apart | 26 | 0.707 | 0.685 | +0.021 |
| boxsil/geo | cameras ≥ 25 deg apart | 22 | 0.696 | 0.648 | +0.048 |
| boxsil/geo | gt95 subset | 30 | 0.699 | 0.660 | +0.039 |
| boxsil/geo | outside gt95 | 18 | 0.707 | 0.682 | +0.024 |
| boxsil/geo | start box hull | 48 | 0.702 | 0.668 | +0.033 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| boxsil/geo | v1 | 48 | 0.702 | 0.668 | 0.668 | 0.702 | 0.702 | 0 |
| boxsil/geo | v2 | 48 | 0.702 | 0.668 | 0.668 | 0.702 | 0.702 | 0 |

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

7 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|
| boxsil/geo | final | 00014960 | 0.734 | dropped 8 zero-area faces |
| boxsil/geo | init | 00016271 | 0.699 | dropped 14 zero-area faces |
| boxsil/geo | round0 | 00016271 | 0.699 | dropped 14 zero-area faces |
| boxsil/geo | final | 00016271 | 0.775 | dropped 14 zero-area faces |
| boxsil/geo | init | 00081261 | 0.777 | dropped 8 zero-area faces |
| boxsil/geo | round0 | 00081261 | 0.777 | dropped 8 zero-area faces |
| boxsil/geo | final | 00081261 | 0.891 | dropped 8 zero-area faces |

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 12 parts
- boxsil/geo init 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo round0 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo final 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo init 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo round0 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo final 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo init 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo round0 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo final 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo init 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo round0 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo final 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- boxsil/geo 00020942: no program (no valid first program)
