# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_paperstart_extra*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## realcad_test50_pcpaper

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| paperstart_extra/geo | final | 1 | 0.289 [–, –] | 0.289 | 0.000 | 0.179 | 0.0088 | 0.7436 | 0.0 | 0 | 0.41 | 16.6 |
| paperstart_extra/geo | init | 1 | 0.154 [–, –] | 0.154 | 0.000 | 0.103 | 0.0294 | 0.6791 | 0.0 | 0 | 0.00 | – |
| paperstart_extra/geo | round0 | 1 | 0.154 [–, –] | 0.154 | 0.000 | 0.103 | 0.0294 | 0.6791 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| paperstart_extra/geo | VGGT inconsistent_views | 1 | 0.289 | 0.154 | +0.135 |
| paperstart_extra/geo | camera class wrong (uses GT) | 1 | 0.289 | 0.154 | +0.135 |
| paperstart_extra/geo | cameras < 25 deg apart | 1 | 0.289 | 0.154 | +0.135 |
| paperstart_extra/geo | gt95 subset | 1 | 0.289 | 0.154 | +0.135 |
| paperstart_extra/geo | start box hull | 1 | 0.289 | 0.154 | +0.135 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| paperstart_extra/geo | v1 | 1 | 0.289 | 0.154 | 0.154 | 0.289 | 0.289 | 0 |
| paperstart_extra/geo | v2 | 1 | 0.289 | 0.154 | 0.154 | 0.289 | 0.289 | 0 |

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

0 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference – over 0 parts
- paperstart_extra/geo: missing 00010361, 00010397, 00011050, 00011412, 00011553, 00011604, 00014960, 00015400, 00015588, 00015690, 00015793, 00015961, 00015962, 00016271, 00016307, 00016424, 00017091, 00017140, 00017160, 00017284, 00017308, 00017363, 00017454, 00017462, 00017637, 00026341, 00037960, 00045236, 00047996, 00050635, 00051954, 00052829, 00068811, 00078629, 00081261, 00082178, 00084665, 00088279, 00091649, 00092611, 00092773, 00094071, 00101787, 00103629, 00106978, 00113091, 00115555 (still running, or crashed: rerun as _partN)
