# --camfree loop with the depth-box judge, 8 parts

Targets `realcad_test50_v2_pc` (new SAM masks, re-run VGGT, consistency-picked cameras; no GT). Gemini 3.8 Flash writes round 0 (`init_r0/`) (results/camfree/init_r0, same as the --camfree run) and 6 edit rounds (`launch.sh`, --judge depthbox). Score: `aln` = 3D IoU after a similarity alignment to the GT CAD (analysis only).

Skipped (Gemini's first program did not build, twice): 00020942.

| part | one-shot (init) | loop final | Δ | best program seen | edits kept |
|---|---|---|---|---|---|
| 00015400 | 0.167 | 0.202 | +0.035 | 0.241 | 1 |
| 00016307 | 0.967 | 0.497 | -0.470 | 0.967 | 4 |
| 00017284 | 0.482 | 0.496 | +0.014 | 0.538 | 3 |
| 00050635 | 0.966 | 0.639 | -0.327 | 0.966 | 2 |
| 00051954 | 0.363 | 0.441 | +0.078 | 0.441 | 3 |
| 00094071 | 0.920 | 0.852 | -0.068 | 0.920 | 2 |
| 00103629 | 0.673 | 0.959 | +0.285 | 0.959 | 1 |
| **mean, 7** | **0.648** | **0.584** | -0.065 | 0.719 | |

Loop vs one-shot W/T/L (|Δ| ≤ 0.02 = tie): 3/1/3.

Per-round keep/reject calls (edits that change aln by more than 0.02): right 11/22 (50%); truly better edits kept 5/10, truly worse rejected 6/12; 20 ties.

Gemini cost: $0.00 (round 0 not included).

## Why it failed (2026-12-03)

Against the `--camfree` run with the same round-0 programs (results/camfree): final 0.584 vs 0.643, and the
per-round calls are right 50% vs 61%. Two thin plates cause most of the loss:

| part | GT proportions | depth sizes | the GT's own box score | one-shot -> final |
|---|---|---|---|---|
| 00016307 | 1 : 0.51 : 0.107 | 1 : 0.51 : 0.058 | 0.544 | 0.967 -> 0.497 |
| 00050635 | 1 : 0.64 : 0.104 | 1 : 0.64 : 0.063 | 0.609 | 0.966 -> 0.639 |

The depth sizes read the thickness of thin plates as ~0.6 of the true one, so a near-perfect one-shot scored
only 0.48 / 0.65 and every edit that made the plate thinner was kept. On the other 5 parts the loop gained
+0.069 (camfree run: +0.055). Over the 50 parts the GT's own box scores below 0.8 on 22 and below 0.7 on 12.

The pair benchmark missed this: its pairs are mostly between the old loops' programs, which are far from the
GT in bigger ways than this bias; few pairs pit a near-perfect program against a slightly thinner one.
