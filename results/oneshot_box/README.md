# One-shot with the depth size box vs the hull box (50 parts, 2 samples each)

Gemini 3.8 Flash, round 0 only, targets `realcad_test50_v2_pc`. Only the size sentence of the prompt differs (`vlm.bbox_text`): hull = 'fits inside a box of about X x Y x Z (upper bound)'; depth = the camera-free per-view depth sizes, longest/middle/shortest. Score: aln (3D IoU after a similarity alignment to the GT CAD). A program that did not build counts 0.

| box | sample 1 | sample 2 | mean of both | failed builds | parts >= 0.8 (mean of samples) |
|---|---|---|---|---|---|
| hull box (today) | 0.640 | 0.607 | **0.624** | 3 | 8 |
| depth box (camera-free) | 0.651 | 0.632 | **0.642** | 2 | 12 |

Paired by part (mean of the 2 samples): depth - hull = +0.018 mean, +0.009 median; W/T/L 24/6/20 (|Δ| ≤ 0.02 = tie). Bootstrap 95% CI of the mean: [-0.047, +0.080].

- Sample-to-sample spread, hull box (today): mean |s1 - s2| = 0.144.
- Sample-to-sample spread, depth box (camera-free): mean |s1 - s2| = 0.093.

## Reading (2026-12-03)

- The depth box helps the one-shot only a little: 0.642 vs 0.624 mean of 2 samples on 50 parts (+0.018, W/T/L
  24/6/20, 95% CI [-0.047, +0.080]): not distinguishable from no effect at this size.
- It makes Gemini steadier: the two samples of a part differ by 0.093 on average with the depth box, 0.144 with the
  hull box; failed builds 2 vs 3.
- Run note: 20 processes at once ran out of memory; 9 hull sample-2 parts were skipped, given the depth fallback
  box, or never run. They were re-run with 2 processes (`runs/*_oneshot_hull_s2_cz*`, `_c4b`) and are included.

| part | hull s1 | hull s2 | depth s1 | depth s2 |
|---|---|---|---|---|
| 00000797 | 0.464 | 0.567 | 0.543 | 0.000 |
| 00007186 | 0.740 | 0.739 | 0.560 | 0.665 |
| 00010361 | 0.442 | 0.178 | 0.071 | 0.126 |
| 00010397 | 0.458 | 0.578 | 0.609 | 0.705 |
| 00011050 | 0.789 | 0.769 | 0.857 | 0.669 |
| 00011412 | 0.783 | 0.895 | 0.685 | 0.738 |
| 00011553 | 0.912 | 0.883 | 0.676 | 0.679 |
| 00011604 | 0.679 | 0.000 | 0.000 | 0.000 |
| 00014960 | 0.727 | 0.817 | 0.000 | 0.000 |
| 00015400 | 0.248 | 0.260 | 0.548 | 0.548 |
| 00015588 | 0.445 | 0.673 | 0.789 | 0.710 |
| 00015690 | 0.464 | fail | fail | 0.626 |
| 00015793 | 0.581 | 0.566 | 0.655 | 0.598 |
| 00015961 | 0.773 | 0.787 | 0.783 | 0.784 |
| 00015962 | 0.834 | 0.868 | 0.576 | 0.592 |
| 00016271 | fail | 0.000 | 0.000 | 0.000 |
| 00016307 | 0.654 | 0.688 | 0.435 | 0.444 |
| 00016424 | 0.861 | 0.703 | 0.903 | 0.893 |
| 00017091 | 0.604 | 0.423 | 0.460 | 0.521 |
| 00017140 | 0.534 | 0.683 | 0.786 | 0.824 |
| 00017160 | 0.820 | 0.327 | 0.738 | 0.764 |
| 00017284 | 0.571 | 0.460 | 0.817 | 0.825 |
| 00017308 | 0.713 | 0.674 | 0.687 | 0.602 |
| 00017363 | 0.863 | 0.766 | 0.839 | 0.640 |
| 00017454 | 0.806 | 0.441 | 0.772 | 0.735 |
| 00017462 | 0.608 | 0.768 | 0.584 | 0.617 |
| 00017637 | 0.388 | 0.410 | 0.939 | 0.978 |
| 00020942 | 0.175 | fail | 0.593 | 0.613 |
| 00026341 | 0.745 | 0.000 | 0.612 | 0.612 |
| 00037960 | 0.630 | 0.588 | 0.686 | 0.832 |
| 00045236 | 0.537 | 0.537 | 0.779 | 0.716 |
| 00047996 | 0.659 | 0.652 | 0.734 | fail |
| 00050635 | 0.877 | 0.720 | 0.668 | 0.671 |
| 00051954 | 0.770 | 0.794 | 0.835 | 0.859 |
| 00052829 | 0.636 | 0.771 | 0.886 | 0.878 |
| 00068811 | 0.890 | 0.926 | 0.921 | 0.923 |
| 00078629 | 0.992 | 0.992 | 0.992 | 0.992 |
| 00081261 | 0.000 | 0.722 | 0.662 | 0.984 |
| 00082178 | 0.422 | 0.531 | 0.728 | 0.692 |
| 00084665 | 0.700 | 0.700 | 0.817 | 0.820 |
| 00088279 | 0.827 | 0.793 | 0.758 | 0.760 |
| 00091649 | 0.714 | 0.757 | 0.756 | 0.759 |
| 00092611 | 0.647 | 0.546 | 0.840 | 0.521 |
| 00092773 | 0.817 | 0.681 | 0.377 | 0.401 |
| 00094071 | 0.784 | 0.697 | 0.812 | 0.655 |
| 00101787 | 0.489 | 0.869 | 0.846 | 0.828 |
| 00103629 | 0.657 | 0.769 | 0.937 | 0.768 |
| 00106978 | 0.815 | 0.791 | 0.642 | 0.546 |
| 00113091 | 0.732 | 0.725 | 0.647 | 0.722 |
| 00115555 | 0.731 | 0.860 | 0.726 | 0.778 |
