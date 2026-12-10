# New judge on the paper's data, from the paper's one-shots (25 parts, set rest)

Same parts and the same starting programs as the paper's image-only runs (`runs/2026-11-29_rc_img_part*`, from the 2026-11-29 archive). Our run: current code, `--camfree --judge boxsil`, the paper's VGGT cameras and depth re-picked by cross-view consistency (`data/realcad/test50_pcpaper`), 6 rounds (`launch.sh`). Masks are the same as the paper's. Score: aln; ours on CAD solids where a mesh is open, the paper's from its repaired-mesh table. W/T/L and Δ are against the paper's one-shot.

| | mean aln | Δ vs one-shot (± s.e.) | W/T/L |
|---|---|---|---|
| paper's one-shot (start for all) | 0.639 | | |
| paper: Ours final (silhouette gate, mask fit) | 0.612 | -0.027 ± 0.031 | 9/2/14 |
| paper: VLM judge final | 0.640 | +0.001 ± 0.029 | 12/3/10 |
| **new judge (boxsil), final** | 0.716 | +0.077 ± 0.022 | 14/10/1 |

New judge − paper's Ours: +0.104 ± 0.037 (17/4/4); new judge − paper's VLM judge: +0.076 ± 0.031 (14/4/7).
New judge's keep/reject calls right: 61/85 edits that change aln by > 0.02. One-shot rescored now: 0.640 (paper table 0.639).

| part | one-shot | paper Ours | paper VLM | new judge | kept |
|---|---|---|---|---|---|
| 00010361 | 0.304 | 0.170 | 0.324 | 0.290 | 2 |
| 00010397 | 0.455 | 0.475 | 0.486 | 0.626 | 2 |
| 00011412 | 0.792 | 0.728 | 0.781 | 0.823 | 1 |
| 00011553 | 0.694 | 0.891 | 0.704 | 0.678 | 1 |
| 00011604 | 0.661 | 0.813 | 0.858 | 0.673 | 1 |
| 00014960 | 0.667 | 0.752 | 0.732 | 0.734 | 2 |
| 00015690 | 0.169 | 0.096 | 0.461 | 0.471 | 3 |
| 00015793 | 0.703 | 0.528 | 0.550 | 0.839 | 1 |
| 00015961 | 0.773 | 0.864 | 0.991 | 0.860 | 2 |
| 00016307 | 0.619 | 0.680 | 0.658 | 0.645 | 2 |
| 00016424 | 0.843 | 0.812 | 0.774 | 0.858 | 3 |
| 00017140 | 0.475 | 0.628 | 0.611 | 0.430 | 2 |
| 00017160 | 0.629 | 0.568 | 0.303 | 0.637 | 2 |
| 00017308 | 0.513 | 0.548 | 0.411 | 0.585 | 5 |
| 00017363 | 0.720 | 0.700 | 0.779 | 0.704 | 4 |
| 00017462 | 0.675 | 0.612 | 0.725 | 0.678 | 2 |
| 00047996 | 0.648 | 0.597 | 0.558 | 0.679 | 1 |
| 00078629 | 0.991 | 0.991 | 0.971 | 0.992 | 0 |
| 00082178 | 0.425 | 0.331 | 0.558 | 0.601 | 4 |
| 00084665 | 0.735 | 0.707 | 0.676 | 0.827 | 2 |
| 00091649 | 0.576 | 0.381 | 0.458 | 0.737 | 2 |
| 00092773 | 0.939 | 0.343 | 0.625 | 0.937 | 0 |
| 00094071 | 0.895 | 0.858 | 0.899 | 0.892 | 2 |
| 00101787 | 0.478 | 0.562 | 0.593 | 0.878 | 2 |
| 00103629 | 0.606 | 0.669 | 0.527 | 0.829 | 3 |
