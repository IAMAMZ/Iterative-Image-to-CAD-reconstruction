# Final evaluation (runs/*_abl_*, 36 expected parts)

Every final program re-scored against the hidden GT after the runs; nothing here was seen by the loop. IoU rule (a): a final program with no computable IoU (open solid) scores 0. Parts with an open GT mesh get no IoU. Ties: |Δ| ≤ 0.005.

| config | parts | IoU mean | IoU median | IoU = 0 (open final) | GT open | Chamfer×1000 median | Chamfer mean | CD (cadrille) median | missing |
|---|---|---|---|---|---|---|---|---|---|
| abl_gemini | 36 | 0.779 | 0.855 | 0 | 6 | 7.67 | 12.05 | 0.1639 | 0 |
| abl_main_s1 | 36 | 0.812 | 0.854 | 0 | 6 | 6.76 | 9.18 | 0.1418 | 0 |
| abl_no_gate | 36 | 0.744 | 0.833 | 1 | 6 | 7.19 | 10.63 | 0.1553 | 0 |
| abl_one_view | 36 | 0.813 | 0.862 | 0 | 6 | 6.90 | 9.92 | 0.1506 | 0 |
| abl_patience1 | 36 | 0.818 | 0.864 | 0 | 6 | 7.20 | 9.81 | 0.1378 | 0 |
| abl_patience2 | 36 | 0.811 | 0.856 | 0 | 6 | 6.76 | 9.38 | 0.1526 | 0 |
| abl_premise_s1 | 36 | 0.743 | 0.859 | 0 | 6 | 9.08 | 12.18 | 0.2727 | 0 |
| abl_self_refine_s1 | 36 | 0.739 | 0.851 | 0 | 6 | 9.30 | 15.36 | 0.2022 | 0 |

## Paired against the same machine's reference

Δ = config − reference on the parts both have (IoU: higher is better; Chamfer: shown as reference − config, so positive is better too). CI: bootstrap 95% over parts.

| config | reference | n | mean ΔIoU [95% CI] | W / T / L | Wilcoxon p | median ΔChamfer (better > 0) |
|---|---|---|---|---|---|---|
| abl_gemini | abl_main_s1 | 30 | -0.033 [-0.064, -0.006] | 6 / 9 / 15 | 0.023 | -0.03 |
| abl_no_gate | abl_main_s1 | 30 | -0.068 [-0.130, -0.015] | 7 / 8 / 15 | 0.043 | -0.02 |
| abl_one_view | abl_main_s1 | 30 | +0.001 [-0.024, +0.033] | 10 / 6 / 14 | 0.454 | -0.07 |
| abl_patience1 | abl_main_s1 | 30 | +0.006 [-0.019, +0.034] | 9 / 12 / 9 | 0.903 | +0.00 |
| abl_patience2 | abl_main_s1 | 30 | -0.002 [-0.019, +0.016] | 8 / 14 / 8 | 0.648 | +0.00 |
| abl_premise_s1 | abl_main_s1 | 30 | -0.069 [-0.131, -0.007] | 4 / 8 / 18 | 0.002 | -0.59 |
| abl_self_refine_s1 | abl_main_s1 | 30 | -0.074 [-0.136, -0.011] | 5 / 8 / 17 | 0.006 | -0.62 |

## Checks

- recomputed vs logged 3D IoU: max difference 0.00e+00 over 263 parts
- abl_no_gate 140600_a065e504_0004: final solid is open, IoU scored 0 (Chamfer 7.32)
