# Final evaluation (runs/*_abl_*, 36 expected parts)

Every final program re-scored against the hidden GT after the runs; nothing here was seen by the loop. IoU rule (a): a final program with no computable IoU (open solid) scores 0. Parts with an open GT mesh get no IoU. Ties: |Δ| ≤ 0.005.

| config | parts | IoU mean | IoU median | IoU = 0 (open final) | GT open | Chamfer×1000 median | Chamfer mean | CD (cadrille) median | missing |
|---|---|---|---|---|---|---|---|---|---|
| abl_depth_only | 36 | 0.782 | 0.855 | 0 | 0 | 6.77 | 9.13 | 0.1537 | 0 |
| abl_fb_text_only | 36 | 0.812 | 0.874 | 0 | 0 | 6.48 | 9.28 | 0.1210 | 0 |
| abl_gemini | 36 | 0.752 | 0.834 | 0 | 0 | 7.67 | 12.05 | 0.1639 | 0 |
| abl_hybrid | 36 | 0.787 | 0.855 | 1 | 0 | 7.52 | 9.36 | 0.1550 | 0 |
| abl_main | 36 | 0.806 | 0.889 | 0 | 0 | 6.89 | 9.03 | 0.1410 | 0 |
| abl_main_rep | 36 | 0.793 | 0.852 | 0 | 0 | 6.87 | 9.68 | 0.1513 | 0 |
| abl_main_s1 | 36 | 0.792 | 0.854 | 0 | 0 | 6.76 | 9.18 | 0.1418 | 0 |
| abl_mask_only | 36 | 0.789 | 0.826 | 0 | 0 | 7.02 | 9.24 | 0.1294 | 0 |
| abl_no_feedback | 36 | 0.770 | 0.858 | 0 | 0 | 7.21 | 10.68 | 0.1565 | 0 |
| abl_no_gate | 36 | 0.757 | 0.833 | 0 | 0 | 7.19 | 10.63 | 0.1553 | 0 |
| abl_no_resid_img | 36 | 0.801 | 0.884 | 0 | 0 | 6.52 | 9.15 | 0.1123 | 0 |
| abl_one_view | 36 | 0.784 | 0.858 | 0 | 0 | 6.90 | 9.92 | 0.1506 | 0 |
| abl_patience1 | 36 | 0.798 | 0.864 | 0 | 0 | 7.20 | 9.81 | 0.1378 | 0 |
| abl_patience2 | 36 | 0.789 | 0.835 | 0 | 0 | 6.76 | 9.38 | 0.1526 | 0 |

## Paired against the same machine's reference

Δ = config − reference on the parts both have (IoU: higher is better; Chamfer: shown as reference − config, so positive is better too). CI: bootstrap 95% over parts.

| config | reference | n | mean ΔIoU [95% CI] | W / T / L | Wilcoxon p | median ΔChamfer (better > 0) |
|---|---|---|---|---|---|---|
| abl_depth_only | abl_main | 36 | -0.024 [-0.053, +0.001] | 6 / 14 / 16 | 0.039 | +0.00 |
| abl_fb_text_only | abl_main | 36 | +0.006 [-0.013, +0.029] | 6 / 18 / 12 | 0.569 | +0.00 |
| abl_gemini | abl_main_s1 | 36 | -0.040 [-0.071, -0.013] | 8 / 10 / 18 | 0.015 | -0.03 |
| abl_hybrid | abl_main | 36 | -0.018 [-0.058, +0.020] | 5 / 17 / 14 | 0.066 | +0.00 |
| abl_main_rep | abl_main | 36 | -0.012 [-0.037, +0.007] | 8 / 17 / 11 | 0.393 | +0.00 |
| abl_main_s1 | abl_main | 36 | -0.013 [-0.051, +0.017] | 9 / 13 / 14 | 0.313 | -0.02 |
| abl_mask_only | abl_main | 36 | -0.017 [-0.059, +0.014] | 8 / 15 / 13 | 0.269 | -0.01 |
| abl_no_feedback | abl_main | 36 | -0.036 [-0.063, -0.013] | 4 / 15 / 17 | 0.002 | -0.16 |
| abl_no_gate | abl_main_s1 | 36 | -0.036 [-0.080, +0.003] | 10 / 9 / 17 | 0.197 | -0.02 |
| abl_no_resid_img | abl_main | 36 | -0.004 [-0.025, +0.017] | 11 / 15 / 10 | 0.946 | +0.00 |
| abl_one_view | abl_main_s1 | 36 | -0.008 [-0.041, +0.025] | 13 / 6 / 17 | 0.390 | -0.07 |
| abl_patience1 | abl_main_s1 | 36 | +0.006 [-0.015, +0.030] | 11 / 14 / 11 | 0.991 | +0.00 |
| abl_patience2 | abl_main_s1 | 36 | -0.003 [-0.024, +0.017] | 10 / 16 / 10 | 0.767 | +0.00 |

`abl_main_rep` vs `abl_main` above is the **same-machine noise floor**: `main` run twice on the same machine. A config's ΔIoU smaller than this gap is not a finding.

`abl_main_s1` vs `abl_main` above is the noise floor: two runs of the same method (different seed and machine).

## Checks

- recomputed vs logged 3D IoU: max difference 9.60e-03 over 459 parts
- abl_hybrid 140600_a065e504_0004: final solid is open, IoU scored 0 (Chamfer 19.56)
