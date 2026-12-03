# Camera-free re-score of saved GT-free candidates

207 candidates from 16 part-runs (gtfree_pc, gtfree_vggt). Truth = 3D IoU after a similarity alignment to the GT CAD (analysis only); scores use the SAM masks only.

## Rank agreement with the truth (Spearman per part-run)

| score | median rho | mean rho | part-runs |
|---|---|---|---|
| fixed | +0.11 | -0.05 | 16 |
| joint | +0.16 | +0.07 | 16 |
| free | +0.26 | +0.27 | 16 |
| free_min | +0.20 | +0.18 | 16 |
| gate_w_iou | -0.05 | -0.07 | 16 |

`gate_w_iou` = the gate's logged silhouette score, rounds only (no init).

## Picking the best-scoring candidate per part-run (mean true aln)

| arm | init (one-shot) | gate final | pick by fixed | pick by joint | pick by free | pick by free_min | oracle best |
|---|---|---|---|---|---|---|---|
| gtfree_pc (8) | 0.584 | 0.566 | 0.587 | 0.589 | 0.631 | 0.625 | 0.725 |
| gtfree_vggt (8) | 0.584 | 0.530 | 0.507 | 0.525 | 0.603 | 0.598 | 0.681 |

## Per part-run: what each score picks

| arm | part | init | final | fixed pick | joint pick | free pick | best |
|---|---|---|---|---|---|---|---|
| gtfree_pc | 00015400 | 0.307 | 0.447 | 0.447 (round_06_kept/mask_fit) | 0.416 (round_06_kept) | 0.461 (round_05_rejected) | 0.615 (round_01_rejected) |
| gtfree_pc | 00016307 | 0.695 | 0.676 | 0.676 (round_06_kept/mask_fit) | 0.733 (round_03_rejected) | 0.733 (round_03_rejected) | 0.793 (round_03_rejected/mask_fit) |
| gtfree_pc | 00017284 | 0.589 | 0.658 | 0.658 (round_01_kept/mask_fit) | 0.670 (round_03_rejected) | 0.670 (round_03_rejected) | 0.755 (round_01_kept) |
| gtfree_pc | 00020942 | 0.167 | 0.167 | 0.237 (init_fit) | 0.164 (round_03_rejected/mask_fit) | 0.396 (round_05_rejected/mask_fit) | 0.396 (round_05_rejected/mask_fit) |
| gtfree_pc | 00050635 | 0.611 | 0.282 | 0.382 (round_04_rejected/mask_fit) | 0.343 (round_03_rejected/mask_fit) | 0.343 (round_03_rejected/mask_fit) | 0.777 (round_01_rejected) |
| gtfree_pc | 00051954 | 0.835 | 0.861 | 0.861 (init_fit) | 0.861 (init_fit) | 0.926 (round_03_rejected/mask_fit) | 0.926 (round_03_rejected/mask_fit) |
| gtfree_pc | 00094071 | 0.825 | 0.790 | 0.790 (round_02_kept/mask_fit) | 0.884 (init_fit) | 0.872 (round_05_rejected/mask_fit) | 0.884 (init_fit) |
| gtfree_pc | 00103629 | 0.640 | 0.644 | 0.644 (round_04_kept/mask_fit) | 0.644 (round_04_kept/mask_fit) | 0.644 (round_04_kept/mask_fit) | 0.657 (round_02_kept) |
| gtfree_vggt | 00015400 | 0.307 | 0.070 | 0.070 (round_05_kept/mask_fit) | 0.273 (init_fit) | 0.273 (init_fit) | 0.427 (round_06_rejected/mask_fit) |
| gtfree_vggt | 00016307 | 0.696 | 0.723 | 0.640 (round_01_kept/mask_fit) | 0.640 (round_01_kept/mask_fit) | 0.740 (round_02_rejected) | 0.756 (round_03_kept) |
| gtfree_vggt | 00017284 | 0.589 | 0.611 | 0.611 (round_02_kept/mask_fit) | 0.624 (round_02_kept) | 0.613 (round_03_rejected/mask_fit) | 0.631 (round_04_rejected/mask_fit) |
| gtfree_vggt | 00020942 | 0.167 | 0.092 | 0.104 (round_05_rejected) | 0.104 (round_05_rejected) | 0.167 (init) | 0.232 (round_03_rejected) |
| gtfree_vggt | 00050635 | 0.610 | 0.433 | 0.422 (round_05_rejected/mask_fit) | 0.422 (round_05_rejected/mask_fit) | 0.739 (round_03_kept) | 0.925 (round_01_kept) |
| gtfree_vggt | 00051954 | 0.836 | 0.825 | 0.724 (round_02_rejected/mask_fit) | 0.724 (round_02_rejected/mask_fit) | 0.850 (round_01_kept/mask_fit) | 0.897 (round_04_rejected) |
| gtfree_vggt | 00094071 | 0.825 | 0.833 | 0.833 (round_02_kept/mask_fit) | 0.794 (round_02_kept) | 0.825 (init) | 0.900 (round_01_rejected/mask_fit) |
| gtfree_vggt | 00103629 | 0.640 | 0.655 | 0.655 (round_04_kept/mask_fit) | 0.621 (round_06_rejected/mask_fit) | 0.621 (round_06_rejected/mask_fit) | 0.678 (round_06_rejected) |

## Reading (2026-12-02)

- Picking by `free` (each view fitted with its own pose and focal, so no camera is trusted) beats Gemini's
  one-shot in both arms: 0.631 vs 0.584 (picked cameras; W/T/L vs init 6/1/1) and 0.603 vs 0.584 (VGGT cameras;
  4/2/2). The gate's own pick loses to the one-shot (0.566 / 0.530).
- Scores that trust the cameras (`fixed`, `joint`, the gate's `w_iou`) rank candidates no better than chance
  (median rho -0.05 to +0.16); `free` is weakly right (+0.26). Much is still left: oracle 0.725 / 0.681.
- Caveats: 8 parts, one run each; the scores were fixed before looking, but this is not a held-out test.
  The candidates came from the loop, so the loop still matters as a generator; only the choice changed.
- Cost: no Gemini; about 2.2 h CPU for 207 candidates (10 workers).
