# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_rc_handover_img_*, 18 parts in gatefix_trusted_parts.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## image-only (VGGT cameras + depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cadrille (photos, one-shot; cadrille/results) | – | 18 | – | – | – | 0.169 | – | – | 0 | – | – | – |
| rc_handover_img/geo | final | 18 | 0.606 [0.515, 0.693] | 0.632 | 0.253 | 0.413 | 0.0037 | 0.0357 | 0.0 | 0 | 0.50 | 15.1 |
| rc_handover_img/geo | init | 18 | 0.622 [0.572, 0.669] | 0.643 | 0.139 | 0.447 | 0.0026 | 0.1108 | 0.0 | 0 | 0.00 | – |
| rc_handover_img/geo | round0 | 18 | 0.525 [0.418, 0.623] | 0.600 | 0.237 | 0.401 | 0.0055 | 0.0491 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| rc_handover_img/geo | VGGT inconsistent_views | 2 | 0.441 | 0.519 | -0.078 |
| rc_handover_img/geo | VGGT ok | 15 | 0.627 | 0.519 | +0.108 |
| rc_handover_img/geo | VGGT symmetric_or_single_view | 1 | 0.621 | 0.613 | +0.008 |
| rc_handover_img/geo | camera class aliased (uses GT) | 5 | 0.652 | 0.493 | +0.159 |
| rc_handover_img/geo | camera class good (uses GT) | 11 | 0.615 | 0.540 | +0.075 |
| rc_handover_img/geo | camera class wrong (uses GT) | 2 | 0.441 | 0.519 | -0.078 |
| rc_handover_img/geo | cameras < 25 deg apart | 6 | 0.659 | 0.529 | +0.130 |
| rc_handover_img/geo | cameras ≥ 25 deg apart | 12 | 0.580 | 0.523 | +0.057 |
| rc_handover_img/geo | gt95 subset | 15 | 0.670 | 0.564 | +0.106 |
| rc_handover_img/geo | outside gt95 | 3 | 0.286 | 0.329 | -0.043 |
| rc_handover_img/geo | start box depth | 1 | 0.188 | 0.333 | -0.145 |
| rc_handover_img/geo | start box hull | 17 | 0.631 | 0.536 | +0.095 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| rc_handover_img/geo | v1 | 18 | 0.606 | 0.525 | 0.622 | 0.614 | 0.636 | 3 |
| rc_handover_img/geo | v2 | 18 | 0.606 | 0.525 | 0.622 | 0.571 | 0.631 | 7 |

## Published numbers on the same dataset (not head-to-head)

OpenRealCAD Table 3, real-domain test: their 30 % test split of the same 392 printed parts (not released; we use test50, a different subset), methods trained on DeepCAD renders plus the other 70 % of these real photos; ours uses none of them. Same Chamfer convention as our `orc` columns (DeepCAD's evaluate_ae_cd.py); their models predict in the canonical frame, so compare with `orc mCD reg` for the oracle setting and with `orc mCD aln` otherwise (stated alignment).

| method | mCD ↓ | IR % ↓ |
|---|---|---|
| DeepCAD* (DINOv3 encoder) | 0.293 | 15.38 |
| Img2CAD† | 0.302 | 30.77 |
| CADCrafter† (no DPO) | 0.309 | 17.09 |
| RealCAD (Sun et al.) | 0.308 | 48.72 |

cadrille on these 18 parts (same photos, eval_realcad protocol = our `cad` column): IoU aligned 0.169, raw 0.136.

## Repaired meshes

0 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 11 parts
- rc_handover_img/geo init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_handover_img/geo round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
- rc_handover_img/geo final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0122; one camera, or VGGT cameras that only fit the GT ones)
