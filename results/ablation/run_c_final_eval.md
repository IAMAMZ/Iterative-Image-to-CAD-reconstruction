# Final evaluation (pdfs/iterative-cad-data_2026-11-29/runs/*_abl_[ps][re]*_s1, 36 expected parts)

Every final program re-scored against the hidden GT after the runs; nothing here was seen by the loop. IoU rule (a): a final program with no computable IoU (open solid) scores 0. Parts with an open GT mesh get no IoU. Ties: |Δ| ≤ 0.005.

| config | parts | IoU mean | IoU median | IoU = 0 (open final) | GT open | Chamfer×1000 median | Chamfer mean | CD (cadrille) median | missing |
|---|---|---|---|---|---|---|---|---|---|
| abl_premise_s1 | 36 | 0.723 | 0.843 | 0 | 0 | 9.08 | 12.18 | 0.2727 | 0 |
| abl_self_refine_s1 | 36 | 0.717 | 0.845 | 0 | 0 | 9.30 | 15.36 | 0.2022 | 0 |

## Paired against the same machine's reference

Δ = config − reference on the parts both have (IoU: higher is better; Chamfer: shown as reference − config, so positive is better too). CI: bootstrap 95% over parts.

| config | reference | n | mean ΔIoU [95% CI] | W / T / L | Wilcoxon p | median ΔChamfer (better > 0) |
|---|---|---|---|---|---|---|

## Checks

- recomputed vs logged 3D IoU: max difference 9.49e-03 over 66 parts
