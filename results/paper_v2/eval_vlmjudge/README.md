# RealCAD evaluation (runs/*_vlmjudge_part*, 48 parts in test50_eval.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

## realcad_test50_v2_pc

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vlmjudge/premise | final | 47 | 0.631 [0.563, 0.696] | 0.714 | 0.050 | 0.491 | 0.0014 | 0.6671 | 0.0 | 3 | 0.33 | 13.1 |
| vlmjudge/premise | init | 47 | 0.651 [0.585, 0.713] | 0.700 | 0.049 | 0.574 | 0.0014 | 0.6535 | 0.0 | 2 | 0.00 | – |
| vlmjudge/premise | round0 | 47 | 0.651 [0.585, 0.713] | 0.700 | 0.049 | 0.574 | 0.0014 | 0.6535 | 0.0 | 2 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| vlmjudge/premise | VGGT inconsistent_views | 17 | 0.567 | 0.566 | +0.001 |
| vlmjudge/premise | VGGT ok | 25 | 0.654 | 0.688 | -0.034 |
| vlmjudge/premise | VGGT symmetric_or_single_view | 5 | 0.739 | 0.758 | -0.019 |
| vlmjudge/premise | camera class 1 view (uses GT) | 1 | 0.674 | 0.673 | +0.000 |
| vlmjudge/premise | camera class aliased (uses GT) | 15 | 0.756 | 0.766 | -0.011 |
| vlmjudge/premise | camera class good (uses GT) | 14 | 0.598 | 0.604 | -0.006 |
| vlmjudge/premise | camera class wrong (uses GT) | 17 | 0.547 | 0.587 | -0.040 |
| vlmjudge/premise | cameras < 25 deg apart | 25 | 0.623 | 0.654 | -0.031 |
| vlmjudge/premise | cameras ≥ 25 deg apart | 22 | 0.641 | 0.648 | -0.007 |
| vlmjudge/premise | gt95 subset | 29 | 0.659 | 0.656 | +0.003 |
| vlmjudge/premise | outside gt95 | 18 | 0.588 | 0.644 | -0.056 |
| vlmjudge/premise | start box hull | 47 | 0.631 | 0.651 | -0.020 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| vlmjudge/premise | v1 | 47 | 0.631 | 0.651 | 0.651 | 0.631 | 0.631 | 0 |
| vlmjudge/premise | v2 | 47 | 0.631 | 0.651 | 0.651 | 0.631 | 0.631 | 0 |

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

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 13 parts
- vlmjudge/premise init 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise round0 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise final 00037960: no target-frame scores (ValueError: degenerate camera registration (scale -0.0264; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise init 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise round0 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise final 00052829: no target-frame scores (ValueError: degenerate camera registration (scale -0.0792; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise init 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise round0 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise final 00084665: no target-frame scores (ValueError: degenerate camera registration (scale -0.0108; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise init 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise round0 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise final 00088279: no target-frame scores (ValueError: degenerate camera registration (scale -0.0114; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise init 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise round0 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise final 00092773: no target-frame scores (ValueError: degenerate camera registration (scale -0.0321; one camera, or VGGT cameras that only fit the GT ones)
- vlmjudge/premise: missing 00020942 (still running, or crashed: rerun as _partN)
