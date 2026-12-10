# New judge on the paper's data, from the paper's one-shots (12 parts, set emptyhull)

Same parts and the same starting programs as the paper's image-only runs (`runs/2026-11-29_rc_img_part*`, from the 2026-11-29 archive). Our run: current code, `--camfree --judge boxsil`, the paper's VGGT cameras and depth re-picked by cross-view consistency (`data/realcad/test50_pcpaper`), 6 rounds (`launch.sh`). Masks are the same as the paper's. Score: aln; ours on CAD solids where a mesh is open, the paper's from its repaired-mesh table. W/T/L and Δ are against the paper's one-shot.

| | mean aln | Δ vs one-shot (± s.e.) | W/T/L |
|---|---|---|---|
| paper's one-shot (start for all) | 0.488 | | |
| paper: Ours final (silhouette gate, mask fit) | 0.305 | -0.183 ± 0.088 | 2/1/9 |
| paper: VLM judge final | 0.491 | +0.003 ± 0.084 | 6/1/5 |
| **new judge (boxsil), final** | 0.717 | +0.229 ± 0.059 | 10/0/2 |

New judge − paper's Ours: +0.412 ± 0.076 (11/1/0); new judge − paper's VLM judge: +0.226 ± 0.072 (9/0/3).
New judge's keep/reject calls right: 24/30 edits that change aln by > 0.02. One-shot rescored now: 0.500 (paper table 0.488).

| part | one-shot | paper Ours | paper VLM | new judge | kept |
|---|---|---|---|---|---|
| 00015400 | 0.330 | 0.092 | 0.460 | 0.304 | 3 |
| 00015588 | 0.000 | 0.285 | 0.542 | 0.515 | 3 |
| 00015962 | 0.674 | 0.120 | 0.737 | 0.878 | 4 |
| 00016271 | 0.267 | 0.141 | 0.427 | 0.804 | 3 |
| 00045236 | 0.822 | 0.748 | 0.908 | 0.744 | 3 |
| 00050635 | 0.610 | 0.153 | 0.296 | 0.824 | 2 |
| 00081261 | 0.484 | 0.365 | 0.385 | 0.736 | 4 |
| 00088279 | 0.474 | 0.778 | 0.480 | 0.809 | 3 |
| 00092611 | 0.152 | 0.152 | 0.461 | 0.602 | 1 |
| 00106978 | 0.613 | 0.407 | 0.527 | 0.841 | 4 |
| 00113091 | 0.671 | 0.377 | 0.497 | 0.751 | 5 |
| 00115555 | 0.757 | 0.039 | 0.173 | 0.794 | 5 |
