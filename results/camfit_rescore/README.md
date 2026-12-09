# Camera-free re-score of saved GT-free candidates

289 candidates from 24 part-runs (gtfree_pc, gtfree_vggt, pair_vggt_signed). Truth = 3D IoU after a similarity alignment to the GT CAD (analysis only); scores use the SAM masks only.

## Rank agreement with the truth (Spearman per part-run)

| score | median rho | mean rho | part-runs |
|---|---|---|---|
| fixed | +0.27 | +0.14 | 23 |
| joint | +0.34 | +0.22 | 23 |
| free | +0.31 | +0.38 | 23 |
| free_min | +0.42 | +0.31 | 23 |
| gate_w_iou | +0.14 | +0.13 | 23 |

`gate_w_iou` = the gate's logged silhouette score, rounds only (no init).

## Picking the best-scoring candidate per part-run (mean true aln)

| arm | init (one-shot) | gate final | pick by fixed | pick by joint | pick by free | pick by free_min | oracle best |
|---|---|---|---|---|---|---|---|
| gtfree_pc (8) | 0.584 | 0.566 | 0.587 | 0.589 | 0.631 | 0.625 | 0.725 |
| gtfree_vggt (8) | 0.584 | 0.530 | 0.507 | 0.525 | 0.603 | 0.598 | 0.681 |
| pair_vggt_signed (8) | 0.636 | 0.860 | 0.840 | 0.851 | 0.866 | 0.863 | 0.879 |

## Decision accuracy

Pairs: every two candidates of a part-run whose true aln differs by more than 0.02 (closer pairs are ties, skipped). A judge decides a pair right if it scores the truly better one higher. Top-1: the judge's pick is within 0.02 of the part-run's best. Regret: best aln minus the pick's aln (mean).

| arm | judge | pairs right | top-1 | regret |
|---|---|---|---|---|
| gtfree_pc | old judge (gate silhouette, rounds only) | 48% (175/365) | 2/8 | 0.087 |
| gtfree_pc | fixed cameras | 52% (268/516) | 1/8 | 0.139 |
| gtfree_pc | joint (one move, cameras trusted) | 60% (309/516) | 2/8 | 0.136 |
| gtfree_pc | new judge: free, cold | 66% (342/516) | 4/8 | 0.095 |
| gtfree_pc | new judge: free, warm | 64% (329/516) | 1/8 | 0.129 |
| gtfree_vggt | old judge (gate silhouette, rounds only) | 39% (132/340) | 1/8 | 0.140 |
| gtfree_vggt | fixed cameras | 40% (192/482) | 0/8 | 0.173 |
| gtfree_vggt | joint (one move, cameras trusted) | 41% (199/482) | 1/8 | 0.155 |
| gtfree_vggt | new judge: free, cold | 55% (263/482) | 2/8 | 0.077 |
| gtfree_vggt | new judge: free, warm | 57% (275/482) | 1/8 | 0.106 |
| pair_vggt_signed | old judge (gate silhouette, rounds only) | 74% (156/211) | 3/7 | 0.030 |
| pair_vggt_signed | fixed cameras | 77% (258/337) | 5/8 | 0.039 |
| pair_vggt_signed | joint (one move, cameras trusted) | 80% (271/337) | 4/8 | 0.029 |
| pair_vggt_signed | new judge: free, cold | 82% (277/337) | 6/8 | 0.013 |

50% pairs right = a coin flip. The old judge is scored on rounds only (it never scored init), so its pairs and best differ slightly from the others'.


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
| pair_vggt_signed | 00015400 | 0.180 | 0.882 | 0.879 (round_06_rejected/mask_fit) | 0.879 (round_06_rejected/mask_fit) | 0.882 (round_03_kept/mask_fit) | 0.882 (round_03_kept/mask_fit) |
| pair_vggt_signed | 00016307 | 0.747 | 0.898 | 0.752 (init_fit) | 0.926 (round_06_rejected) | 0.880 (round_04_rejected) | 0.940 (round_01_kept) |
| pair_vggt_signed | 00017284 | 0.566 | 0.862 | 0.862 (round_04_kept/mask_fit) | 0.862 (round_04_kept/mask_fit) | 0.862 (round_04_kept/mask_fit) | 0.862 (round_04_kept/mask_fit) |
| pair_vggt_signed | 00020942 | 0.381 | 0.525 | 0.511 (round_06_kept/mask_fit) | 0.556 (round_05_rejected/mask_fit) | 0.586 (round_02_kept/mask_fit) | 0.586 (round_02_kept/mask_fit) |
| pair_vggt_signed | 00050635 | 0.834 | 0.913 | 0.913 (init_fit) | 0.818 (round_01_rejected) | 0.913 (init_fit) | 0.913 (init_fit) |
| pair_vggt_signed | 00051954 | 0.774 | 0.977 | 0.977 (round_02_kept/mask_fit) | 0.977 (round_02_kept/mask_fit) | 0.977 (round_02_kept/mask_fit) | 0.978 (round_02_kept) |
| pair_vggt_signed | 00094071 | 0.860 | 0.890 | 0.895 (round_04_rejected/mask_fit) | 0.860 (init_fit) | 0.894 (round_01_kept) | 0.925 (round_04_rejected) |
| pair_vggt_signed | 00103629 | 0.751 | 0.935 | 0.935 (round_02_kept/mask_fit) | 0.926 (round_05_rejected/mask_fit) | 0.933 (round_04_rejected) | 0.947 (round_03_rejected) |

`pair_vggt_signed` = the same loop with GT-fit cameras and VGGT depth (run C of results/realcad_gtposes), its own
Gemini round-0 programs (so its init differs); 00103629 had one view there. Per-round keep/reject accuracy:
`decisions.md`; warm vs cold: `warm.md`.

## Reading (2026-12-03)

- Picking by `free` (each view fitted with its own pose and focal, no camera trusted) beats Gemini's one-shot
  with GT-free cameras: 0.631 vs 0.584 (picked cameras), 0.603 vs 0.584 (VGGT cameras); the loop's own gate
  ends lower (0.566 / 0.530).
- With GT-fit cameras the gate already works (0.860, 86% right per round); `free` matches it (0.866, 77%).
  So the new judge costs little when the cameras are right and helps a lot when they are wrong.
- Caveats: 8 parts, one run each; the score was fixed before looking, but this is not a held-out test.
