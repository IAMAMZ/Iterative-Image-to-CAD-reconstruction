# RealCAD evaluation (runs/*_pair_*, 8 parts in parts8.txt)

Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. **aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer (median, lower is better). IoU rule (a): an open solid or a part with no program scores 0. Ties: |Δ| ≤ 0.005.

## realcad_test50_gt95_mapanything_hullscaled

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pair_ma_signed/geo | final | 8 | 0.827 [0.684, 0.915] | 0.884 | 0.774 | 0.744 | 0.0020 | 0.0024 | 0.0 | 0 | 0.29 | 11.3 |
| pair_ma_signed/geo | init | 8 | 0.637 [0.468, 0.782] | 0.749 | 0.206 | 0.582 | 0.0046 | 0.0433 | 0.0 | 0 | 0.00 | – |
| pair_ma_signed/geo | round0 | 8 | 0.718 [0.580, 0.823] | 0.745 | 0.660 | 0.641 | 0.0032 | 0.0040 | 0.0 | 0 | 0.00 | – |
| pair_ma_split/geo | final | 8 | 0.849 [0.744, 0.923] | 0.887 | 0.800 | 0.801 | 0.0021 | 0.0025 | 0.0 | 0 | 0.32 | 11.8 |
| pair_ma_split/geo | init | 8 | 0.637 [0.468, 0.782] | 0.749 | 0.206 | 0.582 | 0.0046 | 0.0433 | 0.0 | 0 | 0.00 | – |
| pair_ma_split/geo | round0 | 8 | 0.718 [0.580, 0.823] | 0.745 | 0.660 | 0.641 | 0.0032 | 0.0040 | 0.0 | 0 | 0.00 | – |

## realcad_test50_gt95_vggtdepth

| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pair_vggt_signed/geo | final | 8 | 0.860 [0.756, 0.927] | 0.894 | 0.718 | 0.800 | 0.0021 | 0.0025 | 0.0 | 0 | 0.31 | 11.4 |
| pair_vggt_signed/geo | init | 8 | 0.636 [0.468, 0.782] | 0.749 | 0.171 | 0.582 | 0.0046 | 0.0574 | 0.0 | 0 | 0.00 | – |
| pair_vggt_signed/geo | round0 | 8 | 0.724 [0.586, 0.826] | 0.755 | 0.574 | 0.644 | 0.0031 | 0.0054 | 0.0 | 0 | 0.00 | – |

## Strata (final, IoU aln mean)

VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: `hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty (cameras and masks contradict each other) or had < 2 views. Camera separation: the smallest angle between two VGGT cameras (GT-free; the photos were taken from different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit cameras, analysis only).

| config | stratum | n | IoU aln | round0 | Δ (final − round0) |
|---|---|---|---|---|---|
| pair_ma_signed/geo | VGGT inconsistent_views | 4 | 0.754 | 0.655 | +0.098 |
| pair_ma_signed/geo | VGGT ok | 3 | 0.889 | 0.803 | +0.086 |
| pair_ma_signed/geo | VGGT symmetric_or_single_view | 1 | 0.933 | 0.715 | +0.218 |
| pair_ma_signed/geo | camera class 1 view (uses GT) | 1 | 0.933 | 0.715 | +0.218 |
| pair_ma_signed/geo | camera class aliased (uses GT) | 3 | 0.906 | 0.783 | +0.123 |
| pair_ma_signed/geo | camera class good (uses GT) | 1 | 0.854 | 0.795 | +0.059 |
| pair_ma_signed/geo | camera class wrong (uses GT) | 3 | 0.703 | 0.628 | +0.075 |
| pair_ma_signed/geo | cameras < 25 deg apart | 6 | 0.817 | 0.681 | +0.135 |
| pair_ma_signed/geo | cameras ≥ 25 deg apart | 2 | 0.857 | 0.828 | +0.029 |
| pair_ma_signed/geo | gt95 subset | 8 | 0.827 | 0.718 | +0.109 |
| pair_ma_signed/geo | start box hull | 8 | 0.827 | 0.718 | +0.109 |
| pair_ma_split/geo | VGGT inconsistent_views | 4 | 0.798 | 0.655 | +0.142 |
| pair_ma_split/geo | VGGT ok | 3 | 0.890 | 0.803 | +0.088 |
| pair_ma_split/geo | VGGT symmetric_or_single_view | 1 | 0.930 | 0.715 | +0.216 |
| pair_ma_split/geo | camera class 1 view (uses GT) | 1 | 0.930 | 0.715 | +0.216 |
| pair_ma_split/geo | camera class aliased (uses GT) | 3 | 0.924 | 0.783 | +0.141 |
| pair_ma_split/geo | camera class good (uses GT) | 1 | 0.854 | 0.795 | +0.059 |
| pair_ma_split/geo | camera class wrong (uses GT) | 3 | 0.745 | 0.628 | +0.117 |
| pair_ma_split/geo | cameras < 25 deg apart | 6 | 0.846 | 0.681 | +0.165 |
| pair_ma_split/geo | cameras ≥ 25 deg apart | 2 | 0.857 | 0.828 | +0.030 |
| pair_ma_split/geo | gt95 subset | 8 | 0.849 | 0.718 | +0.131 |
| pair_ma_split/geo | start box hull | 8 | 0.849 | 0.718 | +0.131 |
| pair_vggt_signed/geo | VGGT inconsistent_views | 4 | 0.824 | 0.655 | +0.169 |
| pair_vggt_signed/geo | VGGT ok | 3 | 0.883 | 0.803 | +0.081 |
| pair_vggt_signed/geo | VGGT symmetric_or_single_view | 1 | 0.935 | 0.759 | +0.176 |
| pair_vggt_signed/geo | camera class 1 view (uses GT) | 1 | 0.935 | 0.759 | +0.176 |
| pair_vggt_signed/geo | camera class aliased (uses GT) | 3 | 0.922 | 0.783 | +0.138 |
| pair_vggt_signed/geo | camera class good (uses GT) | 1 | 0.861 | 0.795 | +0.066 |
| pair_vggt_signed/geo | camera class wrong (uses GT) | 3 | 0.773 | 0.628 | +0.145 |
| pair_vggt_signed/geo | cameras < 25 deg apart | 6 | 0.855 | 0.689 | +0.166 |
| pair_vggt_signed/geo | cameras ≥ 25 deg apart | 2 | 0.876 | 0.828 | +0.048 |
| pair_vggt_signed/geo | gt95 subset | 8 | 0.860 | 0.724 | +0.137 |
| pair_vggt_signed/geo | start box depth | 1 | 0.935 | 0.759 | +0.176 |
| pair_vggt_signed/geo | start box hull | 7 | 0.850 | 0.719 | +0.131 |

## Abstain policy (secondary)

When a part's measurements fail a GT-free check, fall back instead of keeping the loop's final edit — either to `round0` (after the round-0 silhouette fit) or to `init` (Gemini one-shot before any camera-dependent fit). Certificate v1 (pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT cameras at least 25 deg apart.

| config | certificate | n | final | round0 | init | abstain → round0 | abstain → init | parts abstained |
|---|---|---|---|---|---|---|---|---|
| pair_ma_signed/geo | v1 | 8 | 0.827 | 0.718 | 0.637 | 0.827 | 0.827 | 0 |
| pair_ma_signed/geo | v2 | 8 | 0.827 | 0.718 | 0.637 | 0.827 | 0.827 | 0 |
| pair_ma_split/geo | v1 | 8 | 0.849 | 0.718 | 0.637 | 0.849 | 0.849 | 0 |
| pair_ma_split/geo | v2 | 8 | 0.849 | 0.718 | 0.637 | 0.849 | 0.849 | 0 |
| pair_vggt_signed/geo | v1 | 8 | 0.860 | 0.724 | 0.636 | 0.860 | 0.860 | 0 |
| pair_vggt_signed/geo | v2 | 8 | 0.860 | 0.724 | 0.636 | 0.860 | 0.860 | 0 |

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

- recomputed vs logged 3D IoU (reg, final, closed solids): max difference 0.00e+00 over 24 parts
