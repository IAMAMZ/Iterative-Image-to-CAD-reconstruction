# New judge on the paper's data, from the paper's one-shots (10 parts)

Same 10 parts and the same starting programs as the paper's image-only runs (`runs/2026-11-29_rc_img_part*`, from the 2026-11-29 archive). Our run: current code, `--camfree --judge boxsil`, the paper's VGGT cameras and depth re-picked by cross-view consistency (`data/realcad/test50_pcpaper`), 6 rounds (`launch.sh`). Masks are the same as the paper's. Score: aln; ours on CAD solids where a mesh is open, the paper's from its repaired-mesh table. W/T/L and Δ are against the paper's one-shot.

| | mean aln | Δ vs one-shot (± s.e.) | W/T/L |
|---|---|---|---|
| paper's one-shot (start for all) | 0.640 | | |
| paper: Ours final (silhouette gate, mask fit) | 0.701 | +0.060 ± 0.052 | 7/1/2 |
| paper: VLM judge final | 0.653 | +0.013 ± 0.063 | 5/2/3 |
| **new judge (boxsil), final** | 0.682 | +0.042 ± 0.050 | 5/3/2 |

New judge − paper's Ours: -0.019 ± 0.054 (3/1/6); new judge − paper's VLM judge: +0.029 ± 0.068 (5/1/4).
New judge's keep/reject calls right: 22/31 edits that change aln by > 0.02. One-shot rescored now: 0.638 (paper table 0.640).

| part | one-shot | paper Ours | paper VLM | new judge | kept |
|---|---|---|---|---|---|
| 00011050 | 0.594 | 0.600 | 0.612 | 0.454 | 3 |
| 00017091 | 0.625 | 0.594 | 0.335 | 0.456 | 2 |
| 00017284 | 0.476 | 0.649 | 0.535 | 0.531 | 3 |
| 00017454 | 0.689 | 0.761 | 0.440 | 0.748 | 2 |
| 00017637 | 0.459 | 0.720 | 0.673 | 0.464 | 2 |
| 00026341 | 0.704 | 0.804 | 0.721 | 0.898 | 2 |
| 00037960 | 0.674 | 0.696 | 0.910 | 0.674 | 0 |
| 00051954 | 0.706 | 0.726 | 0.889 | 0.686 | 2 |
| 00052829 | 0.556 | 0.835 | 0.719 | 0.933 | 2 |
| 00068811 | 0.920 | 0.619 | 0.696 | 0.976 | 1 |
