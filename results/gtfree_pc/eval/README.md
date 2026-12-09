# RealCAD evaluation (runs/2026-12-02_gtfree_[vp]*_part*, 8 parts in parts8.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

## image-only (VGGT cameras + depth, SAM masks)

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cadrille (photos, one-shot; cadrille/results) | – | 8 | – | – | – | 0.189 | – | – | 0 | – | – | – |
| gtfree_vggt/geo | final | 8 | 0.530 [0.322, 0.710] | 0.633 | 0.078 | 0.406 | 0.0051 | 1.1044 | 0.0 | 0 | 0.46 | 16.9 |
| gtfree_vggt/geo | init | 8 | 0.584 [0.421, 0.723] | 0.625 | 0.049 | 0.513 | 0.0056 | 0.5985 | 0.0 | 0 | 0.00 | – |
| gtfree_vggt/geo | round0 | 8 | 0.469 [0.274, 0.652] | 0.507 | 0.070 | 0.389 | 0.0054 | 0.5985 | 0.0 | 0 | 0.00 | – |

## realcad_test50_pc

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gtfree_pc/geo | final | 8 | 0.566 [0.401, 0.712] | 0.651 | 0.082 | 0.437 | 0.0050 | 0.8949 | 0.0 | 0 | 0.48 | 16.6 |
| gtfree_pc/geo | init | 8 | 0.584 [0.421, 0.723] | 0.626 | 0.041 | 0.513 | 0.0056 | 0.6118 | 0.0 | 0 | 0.00 | – |
| gtfree_pc/geo | round0 | 8 | 0.508 [0.343, 0.678] | 0.483 | 0.066 | 0.428 | 0.0070 | 0.8958 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| gtfree_pc/geo | VGGT inconsistent_views | 4 | 0.439 | 0.430 | +0.009 |
| gtfree_pc/geo | VGGT ok | 3 | 0.708 | 0.581 | +0.127 |
| gtfree_pc/geo | VGGT symmetric_or_single_view | 1 | 0.644 | 0.605 | +0.040 |
| gtfree_pc/geo | camera class 1 view (uses GT) | 1 | 0.644 | 0.605 | +0.040 |
| gtfree_pc/geo | camera class aliased (uses GT) | 3 | 0.776 | 0.690 | +0.085 |
| gtfree_pc/geo | camera class good (uses GT) | 1 | 0.658 | 0.532 | +0.125 |
| gtfree_pc/geo | camera class wrong (uses GT) | 3 | 0.299 | 0.286 | +0.012 |
| gtfree_pc/geo | cameras < 25 deg apart | 6 | 0.513 | 0.442 | +0.071 |
| gtfree_pc/geo | cameras ≥ 25 deg apart | 2 | 0.724 | 0.708 | +0.016 |
| gtfree_pc/geo | gt95 subset | 8 | 0.566 | 0.508 | +0.057 |
| gtfree_pc/geo | start box depth | 1 | 0.644 | 0.605 | +0.040 |
| gtfree_pc/geo | start box hull | 7 | 0.554 | 0.495 | +0.060 |
| gtfree_vggt/geo | VGGT inconsistent_views | 4 | 0.355 | 0.325 | +0.030 |
| gtfree_vggt/geo | VGGT ok | 3 | 0.722 | 0.615 | +0.107 |
| gtfree_vggt/geo | VGGT symmetric_or_single_view | 1 | 0.655 | 0.605 | +0.050 |
| gtfree_vggt/geo | camera class 1 view (uses GT) | 1 | 0.655 | 0.605 | +0.050 |
| gtfree_vggt/geo | camera class aliased (uses GT) | 3 | 0.793 | 0.718 | +0.075 |
| gtfree_vggt/geo | camera class good (uses GT) | 1 | 0.611 | 0.525 | +0.086 |
| gtfree_vggt/geo | camera class wrong (uses GT) | 3 | 0.198 | 0.154 | +0.044 |
| gtfree_vggt/geo | cameras < 25 deg apart | 6 | 0.466 | 0.399 | +0.068 |
| gtfree_vggt/geo | cameras ≥ 25 deg apart | 2 | 0.722 | 0.678 | +0.043 |
| gtfree_vggt/geo | gt95 subset | 8 | 0.530 | 0.469 | +0.062 |
| gtfree_vggt/geo | start box depth | 4 | 0.313 | 0.267 | +0.046 |
| gtfree_vggt/geo | start box hull | 4 | 0.748 | 0.670 | +0.078 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| gtfree_pc/geo | v1 | 8 | 0.566 | 0.508 | 0.584 | 0.566 | 0.566 | 0 |
| gtfree_pc/geo | v2 | 8 | 0.566 | 0.508 | 0.584 | 0.566 | 0.566 | 0 |
| gtfree_vggt/geo | v1 | 8 | 0.530 | 0.469 | 0.584 | 0.509 | 0.591 | 5 |
| gtfree_vggt/geo | v2 | 8 | 0.530 | 0.469 | 0.584 | 0.479 | 0.587 | 6 |

## Published numbers on the same dataset (not head-to-head)

OpenRealCAD Table 3, real-domain test: their 30 % test split of the same 392 printed parts (not released; we use test50, a different subset), methods trained on DeepCAD renders plus the other 70 % of these real photos; ours uses none of them. Same Chamfer convention as our `orc` columns (DeepCAD's evaluate_ae_cd.py); their models predict in the canonical frame, so compare with `orc mCD reg` for the oracle setting and with `orc mCD aln` otherwise (stated alignment).

| method | mCD ↓ | IR % ↓ |
|---|---|---|
| DeepCAD* (DINOv3 encoder) | 0.293 | 15.38 |
| Img2CAD† | 0.302 | 30.77 |
| CADCrafter† (no DPO) | 0.309 | 17.09 |
| RealCAD (Sun et al.) | 0.308 | 48.72 |

cadrille on these 8 parts (same photos, eval_realcad protocol = our `cad` column): IoU aligned 0.189, raw 0.161.

## Checks

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 4 parts
- gtfree_pc/geo init 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- gtfree_pc/geo round0 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- gtfree_pc/geo final 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- gtfree_vggt/geo init 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- gtfree_vggt/geo round0 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
- gtfree_vggt/geo final 00103629: no target-frame scores (ValueError: degenerate camera registration (scale 0; one camera, or VGGT cameras that only fit the GT ones mirro)
