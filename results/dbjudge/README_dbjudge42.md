# --camfree loop with the depth-box judge, 8 parts (dbjudge42)

Targets `realcad_test50_v2_pc` (new SAM masks, re-run VGGT, consistency-picked cameras; no GT). Gemini 3.8 Flash writes round 0 (`init_r0/`) (results/camfree/init_r0, same as the --camfree run) and 6 edit rounds (`launch.sh`, --judge depthbox). Score: `aln` = 3D IoU after a similarity alignment to the GT CAD (analysis only).

| part | one-shot (init) | loop final | Δ | best program seen | edits kept |
|---|---|---|---|---|---|
| 00000797 | 0.464 | 0.500 | +0.036 | 0.614 | 3 |
| 00011412 | 0.783 | 0.829 | +0.046 | 0.832 | 3 |
| 00015690 | 0.464 | 0.464 | +0.000 | 0.524 | 0 |
| 00016424 | 0.861 | 0.839 | -0.023 | 0.867 | 1 |
| 00017363 | 0.863 | 0.875 | +0.012 | 0.875 | 1 |
| 00037960 | 0.630 | 0.769 | +0.139 | 0.771 | 3 |
| 00078629 | 0.992 | 0.897 | -0.095 | 0.992 | 2 |
| 00091649 | 0.714 | 0.734 | +0.020 | 0.796 | 2 |
| 00113091 | 0.732 | 0.735 | +0.003 | 0.752 | 2 |
| 00007186 | 0.740 | 0.948 | +0.208 | 0.948 | 3 |
| 00011553 | 0.912 | 0.877 | -0.035 | 0.918 | 4 |
| 00015793 | 0.581 | 0.922 | +0.341 | 0.939 | 5 |
| 00017091 | 0.604 | 0.566 | -0.038 | 0.604 | 2 |
| 00017454 | 0.806 | 0.768 | -0.038 | 0.806 | 1 |
| 00045236 | 0.537 | 0.534 | -0.003 | 0.543 | 3 |
| 00081261 | 0.000 | 0.000 | +0.000 | 0.000 | 2 |
| 00092611 | 0.647 | 0.614 | -0.033 | 0.647 | 1 |
| 00115555 | 0.731 | 0.731 | +0.000 | 0.744 | 0 |
| 00010361 | 0.442 | 0.232 | -0.210 | 0.442 | 1 |
| 00011604 | 0.679 | 0.000 | -0.679 | 0.841 | 4 |
| 00015961 | 0.773 | 0.836 | +0.063 | 0.993 | 1 |
| 00017140 | 0.534 | 0.638 | +0.104 | 0.638 | 1 |
| 00017462 | 0.608 | 0.725 | +0.117 | 0.742 | 2 |
| 00047996 | 0.659 | 0.689 | +0.031 | 0.689 | 2 |
| 00082178 | 0.422 | 0.422 | +0.000 | 0.507 | 0 |
| 00092773 | 0.817 | 0.957 | +0.140 | 0.957 | 2 |
| 00010397 | 0.458 | 0.690 | +0.232 | 0.716 | 4 |
| 00014960 | 0.727 | 0.592 | -0.135 | 0.727 | 1 |
| 00015962 | 0.834 | 0.834 | +0.000 | 0.856 | 0 |
| 00017160 | 0.820 | 0.706 | -0.114 | 0.820 | 1 |
| 00017637 | 0.388 | 0.481 | +0.093 | 0.481 | 2 |
| 00052829 | 0.636 | 0.602 | -0.033 | 0.638 | 1 |
| 00084665 | 0.700 | 0.841 | +0.141 | 0.855 | 2 |
| 00101787 | 0.489 | 0.937 | +0.448 | 0.938 | 3 |
| 00011050 | 0.789 | 0.615 | -0.174 | 0.826 | 4 |
| 00015588 | 0.445 | 0.436 | -0.009 | 0.500 | 2 |
| 00016271 | 0.000 | 0.000 | +0.000 | 0.000 | 1 |
| 00017308 | 0.713 | 0.783 | +0.070 | 0.783 | 1 |
| 00026341 | 0.745 | 0.745 | +0.000 | 0.898 | 0 |
| 00068811 | 0.890 | 0.946 | +0.056 | 0.946 | 1 |
| 00088279 | 0.827 | 0.878 | +0.050 | 0.878 | 3 |
| 00106978 | 0.815 | 0.684 | -0.131 | 0.848 | 1 |
| **mean, 42** | **0.649** | **0.664** | +0.014 | 0.731 | |

Loop vs one-shot W/T/L (|Δ| ≤ 0.02 = tie): 18/11/13.

Per-round keep/reject calls (edits that change aln by more than 0.02): right 75/133 (56%); truly better edits kept 27/63, truly worse rejected 48/70; 110 ties.

Gemini cost: $0.00 (round 0 not included).

## Notes (2026-12-03)

Starting programs: the sample-1 hull-prompted one-shots of results/oneshot_box (init42/source.txt), not init_r0.
aln = 0 means the mesh is not watertight (camfit_rescore.true_aln), not a bad shape: 00081261 and 00016271
(every program) and 00011604 (round 3 on, including the final) cannot be scored and are left out below.

| set | parts | one-shot | loop final | change (± s.e.) | W/T/L | median change |
|---|---|---|---|---|---|---|
| this run, scorable | 39 | 0.682 | 0.715 | +0.033 ± 0.020 | 18/9/12 | +0.003 |
| dbjudge2 (README_dbjudge2.md) | 7 | 0.648 | 0.686 | +0.038 ± 0.087 | 4/1/2 | +0.068 |
| **both** | **46** | 0.677 | 0.710 | **+0.034 ± 0.021** | 22/10/14 | +0.008 |

About 1.6 standard errors: a small gain, not yet certain. The keep/reject calls are right 56% here (74% on the
7 parts): the box mostly protects against big losses but large drops remain (00010361 -0.21, 00011050 -0.17,
00014960 -0.14, 00106978 -0.13) and the best program seen averages 0.73 vs 0.71 final.
