# Warm-started vs cold free fit

207 candidates, 16 part-runs. Cold: 24 starts, best 3 polished (600 evals). Warm: start from the previous program's per-view fit (400 evals), plus the best coarse start if it beats the warm one by 0.02.

- Time per candidate (free fit only): warm 53.0 s mean. Cold run: about 2.2 h for fixed + joint + free on 10 workers (free alone not timed separately).
- Score warm - cold: mean +0.0023, median -0.0015; warm lower by > 0.02 on 35/207, higher by > 0.02 on 32/207 (a lower score = the warm search missed a better pose).

| score | median rho | mean rho |
|---|---|---|
| cold | +0.26 | +0.27 |
| warm | +0.30 | +0.26 |

| arm | init (one-shot) | gate final | pick by cold | pick by warm | oracle |
|---|---|---|---|---|---|
| gtfree_pc (8) | 0.584 | 0.566 | 0.631 | 0.597 | 0.725 |
| gtfree_vggt (8) | 0.584 | 0.530 | 0.603 | 0.574 | 0.681 |

| arm | part | init | pick by cold | pick by warm |
|---|---|---|---|---|
| gtfree_pc | 00015400 | 0.307 | 0.461 (round_05_rejected) | 0.447 (round_04_rejected/mask_fit) |
| gtfree_pc | 00016307 | 0.695 | 0.733 (round_03_rejected) | 0.733 (round_03_rejected) |
| gtfree_pc | 00017284 | 0.589 | 0.670 (round_03_rejected) | 0.670 (round_03_rejected) |
| gtfree_pc | 00020942 | 0.167 | 0.396 (round_05_rejected/mask_fit) | 0.237 (init_fit) |
| gtfree_pc | 00050635 | 0.611 | 0.343 (round_03_rejected/mask_fit) | 0.343 (round_03_rejected/mask_fit) |
| gtfree_pc | 00051954 | 0.835 | 0.926 (round_03_rejected/mask_fit) | 0.861 (init_fit) |
| gtfree_pc | 00094071 | 0.825 | 0.872 (round_05_rejected/mask_fit) | 0.839 (round_05_rejected) |
| gtfree_pc | 00103629 | 0.640 | 0.644 (round_04_kept/mask_fit) | 0.644 (round_04_kept/mask_fit) |
| gtfree_vggt | 00015400 | 0.307 | 0.273 (init_fit) | 0.273 (init_fit) |
| gtfree_vggt | 00016307 | 0.696 | 0.740 (round_02_rejected) | 0.640 (round_01_kept/mask_fit) |
| gtfree_vggt | 00017284 | 0.589 | 0.613 (round_03_rejected/mask_fit) | 0.613 (round_03_rejected/mask_fit) |
| gtfree_vggt | 00020942 | 0.167 | 0.167 (init) | 0.104 (round_05_rejected) |
| gtfree_vggt | 00050635 | 0.610 | 0.739 (round_03_kept) | 0.709 (round_04_rejected) |
| gtfree_vggt | 00051954 | 0.836 | 0.850 (round_01_kept/mask_fit) | 0.803 (round_01_kept) |
| gtfree_vggt | 00094071 | 0.825 | 0.825 (init) | 0.831 (init_fit) |
| gtfree_vggt | 00103629 | 0.640 | 0.621 (round_06_rejected/mask_fit) | 0.621 (round_06_rejected/mask_fit) |

## Reading

- Speed: warm 53 s per candidate with 10 parallel workers (6-19 s alone); the longest part-run took 18 min
  (cold run with all three scores: 2.2 h). About 3-4x faster for the free fit.
- Quality: the warm pick is worse (0.597 / 0.574 vs cold 0.631 / 0.603), only just above the one-shot (0.584).
- The two searches disagree by more than 0.02 on a third of the candidates, both ways about equally. So the
  free score carries search noise of about the size of the gaps between candidates, and part of the cold
  pick's gain is luck of the search. A more stable fit (more starts or a smoother loss) matters more than speed.
