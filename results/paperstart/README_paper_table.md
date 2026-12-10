# The paper's image-only table with the new judge (48 parts)

All rows scored by the paper's evaluator (`realcad_eval.py`) on the same parts; repair = `--repair`. The new judge starts from the paper's one-shot programs, on the paper's VGGT data with consistency-picked cameras. Chamfer = median aligned OpenRealCAD Chamfer. $/part = the run's model cost per part (ours: the loop, plus the paper's one-shot cost).

| Method | n | Aligned IoU, strict [95% CI] | Aligned IoU, repair | Target-frame IoU (strict / repair) | Unit-cube IoU | Chamfer | $/part |
|---|---|---|---|---|---|---|---|
| Flash one-shot, before the mask fit (paper) | 48 | 0.592 [0.532, 0.649] | 0.592 | 0.059 / 0.059 | 0.441 | 0.0025 | $0.11 |
| Round 0, after the mask fit (paper) | 48 | 0.522 [0.448, 0.596] | 0.522 | 0.095 / 0.095 | 0.392 | 0.0024 | $0.11 |
| VLM judge, final (paper) | 48 | 0.580 [0.519, 0.641] | 0.595 | 0.096 / 0.096 | 0.427 | 0.0021 | $0.51 |
| Ours, final (paper: silhouette gate) | 48 | 0.545 [0.472, 0.615] | 0.545 | 0.102 / 0.102 | 0.352 | 0.0026 | $0.63 |
| **New judge (boxsil), final** (from the paper's one-shot) | 48 | 0.668 [0.602, 0.729] | 0.700 | 0.067 / 0.067 | 0.570 | 0.0017 | $0.47 |
