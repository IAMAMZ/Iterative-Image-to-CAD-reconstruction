# RealCAD evaluation, sensitivity analysis: export defects repaired (runs/*_paperstart*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same scorer with one change: a mesh that fails the watertight check only because of how it was stored (zero-area triangles from CadQuery's STL export; a solid touching itself along an edge) is made watertight without moving a vertex and scored the same way, if its CAD solid passes `check_solid` with every shell closed and the volumes agree within 0.1 %. Every other prediction keeps its primary score; the predictions this changed are listed under *Repaired meshes*. `open` below counts the meshes still scored 0.

## realcad_test50_pcpaper

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| paperstart/geo | final | 10 | 0.682 [0.562, 0.801] | 0.680 | 0.076 | 0.556 | 0.0019 | 0.6317 | 0.0 | 0 | 0.32 | 12.3 |
| paperstart/geo | init | 10 | 0.638 [0.561, 0.721] | 0.650 | 0.059 | 0.533 | 0.0026 | 0.3154 | 0.0 | 0 | 0.00 | – |
| paperstart/geo | round0 | 10 | 0.638 [0.561, 0.721] | 0.650 | 0.059 | 0.533 | 0.0026 | 0.3154 | 0.0 | 0 | 0.00 | – |
| paperstart_emptyhull/geo | final | 12 | 0.717 [0.620, 0.795] | 0.773 | 0.026 | 0.599 | 0.0008 | 0.6352 | 0.0 | 0 | 0.40 | 15.9 |
| paperstart_emptyhull/geo | init | 12 | 0.488 [0.346, 0.618] | 0.547 | 0.009 | 0.289 | 0.0026 | 0.3931 | 0.0 | 0 | 0.00 | – |
| paperstart_emptyhull/geo | round0 | 12 | 0.488 [0.346, 0.618] | 0.547 | 0.009 | 0.289 | 0.0026 | 0.3931 | 0.0 | 0 | 0.00 | – |
| paperstart_rest/geo | final | 18 | 0.601 [0.473, 0.718] | 0.659 | 0.066 | 0.480 | 0.0017 | 0.5989 | 11.1 | 0 | 0.31 | 12.9 |
| paperstart_rest/geo | init | 18 | 0.554 [0.425, 0.673] | 0.647 | 0.070 | 0.388 | 0.0020 | 0.3925 | 11.1 | 0 | 0.00 | – |
| paperstart_rest/geo | round0 | 18 | 0.554 [0.425, 0.673] | 0.647 | 0.070 | 0.388 | 0.0020 | 0.3925 | 11.1 | 0 | 0.00 | – |
| paperstart_rest2/geo | final | 9 | 0.787 [0.716, 0.856] | 0.827 | 0.124 | 0.761 | 0.0023 | 0.4919 | 0.0 | 0 | 0.37 | 14.1 |
| paperstart_rest2/geo | init | 9 | 0.670 [0.566, 0.778] | 0.652 | 0.140 | 0.586 | 0.0032 | 0.5035 | 0.0 | 0 | 0.00 | – |
| paperstart_rest2/geo | round0 | 9 | 0.670 [0.566, 0.778] | 0.652 | 0.140 | 0.586 | 0.0032 | 0.5035 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| paperstart/geo | VGGT inconsistent_views | 1 | 0.686 | 0.705 | -0.019 |
| paperstart/geo | VGGT ok | 8 | 0.682 | 0.625 | +0.057 |
| paperstart/geo | VGGT symmetric_or_single_view | 1 | 0.674 | 0.674 | +0.000 |
| paperstart/geo | camera class aliased (uses GT) | 4 | 0.771 | 0.747 | +0.024 |
| paperstart/geo | camera class good (uses GT) | 4 | 0.476 | 0.533 | -0.056 |
| paperstart/geo | camera class wrong (uses GT) | 2 | 0.916 | 0.630 | +0.285 |
| paperstart/geo | cameras < 25 deg apart | 6 | 0.819 | 0.708 | +0.111 |
| paperstart/geo | cameras ≥ 25 deg apart | 4 | 0.476 | 0.533 | -0.056 |
| paperstart/geo | gt95 subset | 6 | 0.593 | 0.596 | -0.003 |
| paperstart/geo | outside gt95 | 4 | 0.816 | 0.701 | +0.114 |
| paperstart/geo | start box hull | 10 | 0.682 | 0.638 | +0.044 |
| paperstart_emptyhull/geo | VGGT inconsistent_views | 11 | 0.708 | 0.489 | +0.220 |
| paperstart_emptyhull/geo | VGGT ok | 1 | 0.809 | 0.473 | +0.335 |
| paperstart_emptyhull/geo | camera class aliased (uses GT) | 1 | 0.602 | 0.147 | +0.454 |
| paperstart_emptyhull/geo | camera class wrong (uses GT) | 11 | 0.727 | 0.518 | +0.209 |
| paperstart_emptyhull/geo | cameras < 25 deg apart | 6 | 0.685 | 0.408 | +0.277 |
| paperstart_emptyhull/geo | cameras ≥ 25 deg apart | 6 | 0.748 | 0.567 | +0.182 |
| paperstart_emptyhull/geo | gt95 subset | 4 | 0.616 | 0.393 | +0.224 |
| paperstart_emptyhull/geo | outside gt95 | 8 | 0.767 | 0.535 | +0.232 |
| paperstart_emptyhull/geo | start box hull | 12 | 0.717 | 0.488 | +0.229 |
| paperstart_rest/geo | VGGT inconsistent_views | 4 | 0.772 | 0.724 | +0.049 |
| paperstart_rest/geo | VGGT ok | 11 | 0.475 | 0.426 | +0.049 |
| paperstart_rest/geo | VGGT symmetric_or_single_view | 3 | 0.836 | 0.797 | +0.039 |
| paperstart_rest/geo | camera class aliased (uses GT) | 7 | 0.775 | 0.727 | +0.047 |
| paperstart_rest/geo | camera class good (uses GT) | 8 | 0.499 | 0.444 | +0.055 |
| paperstart_rest/geo | camera class wrong (uses GT) | 3 | 0.469 | 0.443 | +0.026 |
| paperstart_rest/geo | cameras < 25 deg apart | 9 | 0.663 | 0.627 | +0.036 |
| paperstart_rest/geo | cameras ≥ 25 deg apart | 9 | 0.539 | 0.480 | +0.059 |
| paperstart_rest/geo | gt95 subset | 13 | 0.584 | 0.530 | +0.053 |
| paperstart_rest/geo | outside gt95 | 5 | 0.646 | 0.615 | +0.031 |
| paperstart_rest/geo | start box hull | 18 | 0.601 | 0.554 | +0.047 |
| paperstart_rest2/geo | VGGT inconsistent_views | 1 | 0.601 | 0.422 | +0.179 |
| paperstart_rest2/geo | VGGT ok | 7 | 0.808 | 0.714 | +0.094 |
| paperstart_rest2/geo | VGGT symmetric_or_single_view | 1 | 0.829 | 0.604 | +0.224 |
| paperstart_rest2/geo | camera class 1 view (uses GT) | 1 | 0.829 | 0.604 | +0.224 |
| paperstart_rest2/geo | camera class aliased (uses GT) | 3 | 0.885 | 0.856 | +0.030 |
| paperstart_rest2/geo | camera class good (uses GT) | 3 | 0.754 | 0.618 | +0.136 |
| paperstart_rest2/geo | camera class wrong (uses GT) | 2 | 0.669 | 0.501 | +0.168 |
| paperstart_rest2/geo | cameras < 25 deg apart | 5 | 0.786 | 0.656 | +0.131 |
| paperstart_rest2/geo | cameras ≥ 25 deg apart | 4 | 0.788 | 0.687 | +0.101 |
| paperstart_rest2/geo | gt95 subset | 8 | 0.810 | 0.700 | +0.110 |
| paperstart_rest2/geo | outside gt95 | 1 | 0.601 | 0.422 | +0.179 |
| paperstart_rest2/geo | start box depth | 1 | 0.829 | 0.604 | +0.224 |
| paperstart_rest2/geo | start box hull | 8 | 0.782 | 0.678 | +0.104 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| paperstart/geo | v1 | 10 | 0.682 | 0.638 | 0.638 | 0.682 | 0.682 | 0 |
| paperstart/geo | v2 | 10 | 0.682 | 0.638 | 0.638 | 0.682 | 0.682 | 0 |
| paperstart_emptyhull/geo | v1 | 12 | 0.717 | 0.488 | 0.488 | 0.717 | 0.717 | 0 |
| paperstart_emptyhull/geo | v2 | 12 | 0.717 | 0.488 | 0.488 | 0.717 | 0.717 | 0 |
| paperstart_rest/geo | v1 | 18 | 0.601 | 0.554 | 0.554 | 0.601 | 0.601 | 0 |
| paperstart_rest/geo | v2 | 18 | 0.601 | 0.554 | 0.554 | 0.601 | 0.601 | 0 |
| paperstart_rest2/geo | v1 | 9 | 0.787 | 0.670 | 0.670 | 0.787 | 0.787 | 0 |
| paperstart_rest2/geo | v2 | 9 | 0.787 | 0.670 | 0.670 | 0.787 | 0.787 | 0 |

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

2 predictions scored as repaired; 0 open meshes keep their 0.

| config | stage | part | IoU aln | repair |
|---|---|---|---|---|
| paperstart_rest/geo | final | 00014960 | 0.734 | dropped 8 zero-area faces |
| paperstart_emptyhull/geo | final | 00016271 | 0.804 | dropped 14 zero-area faces |

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 15 parts
- paperstart_emptyhull/geo init 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_emptyhull/geo round0 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_emptyhull/geo final 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo init 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo round0 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo final 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo init 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo round0 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- paperstart/geo final 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo init 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo round0 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo final 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- paperstart_rest2/geo init 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- paperstart_rest2/geo round0 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- paperstart_rest2/geo final 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- paperstart_rest/geo 00047996: no program (no valid first program)
- paperstart_rest/geo 00091649: no program (no valid first program)
- paperstart_emptyhull/geo: missing 00010361, 00010397, 00011050, 00011412, 00011553, 00011604, 00014960, 00015690, 00015793, 00015961, 00016307, 00016424, 00017091, 00017140, 00017160, 00017284, 00017308, 00017363, 00017454, 00017462, 00017637, 00020942, 00026341, 00037960, 00047996, 00051954, 00052829, 00068811, 00078629, 00082178, 00084665, 00091649, 00092773, 00094071, 00101787, 00103629 (still running, or crashed: rerun as _partN)
- paperstart/geo: missing 00010361, 00010397, 00011412, 00011553, 00011604, 00014960, 00015400, 00015588, 00015690, 00015793, 00015961, 00015962, 00016271, 00016307, 00016424, 00017140, 00017160, 00017308, 00017363, 00017462, 00020942, 00045236, 00047996, 00050635, 00078629, 00081261, 00082178, 00084665, 00088279, 00091649, 00092611, 00092773, 00094071, 00101787, 00103629, 00106978, 00113091, 00115555 (still running, or crashed: rerun as _partN)
- paperstart_rest2/geo: missing 00010361, 00010397, 00011050, 00011412, 00011553, 00011604, 00014960, 00015400, 00015588, 00015690, 00015793, 00015961, 00015962, 00016271, 00016307, 00016424, 00017091, 00017140, 00017160, 00017284, 00017308, 00017454, 00017462, 00017637, 00020942, 00026341, 00037960, 00045236, 00050635, 00051954, 00052829, 00068811, 00078629, 00081261, 00088279, 00092611, 00106978, 00113091, 00115555 (still running, or crashed: rerun as _partN)
- paperstart_rest/geo: missing 00011050, 00015400, 00015588, 00015962, 00016271, 00017091, 00017284, 00017363, 00017454, 00017637, 00020942, 00026341, 00037960, 00045236, 00050635, 00051954, 00052829, 00068811, 00081261, 00082178, 00084665, 00088279, 00092611, 00092773, 00094071, 00101787, 00103629, 00106978, 00113091, 00115555 (still running, or crashed: rerun as _partN)
