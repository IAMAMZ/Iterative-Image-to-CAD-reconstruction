# --camfree loop with the depth-box judge, 8 parts (dbjudge2)

Targets `realcad_test50_v2_pc` (new SAM masks, re-run VGGT, consistency-picked cameras; no GT). Gemini 3.8 Flash writes round 0 (`init_r0/`) (results/camfree/init_r0, same as the --camfree run) and 6 edit rounds (`launch.sh`, --judge depthbox). Score: `aln` = 3D IoU after a similarity alignment to the GT CAD (analysis only).

Skipped (Gemini's first program did not build, twice): 00020942.

| part | one-shot (init) | loop final | Δ | best program seen | edits kept |
|---|---|---|---|---|---|
| 00015400 | 0.167 | 0.294 | +0.126 | 0.323 | 3 |
| 00016307 | 0.967 | 0.608 | -0.359 | 0.967 | 1 |
| 00017284 | 0.482 | 0.563 | +0.082 | 0.563 | 4 |
| 00050635 | 0.966 | 0.966 | +0.000 | 0.966 | 0 |
| 00051954 | 0.363 | 0.775 | +0.411 | 0.775 | 3 |
| 00094071 | 0.920 | 0.855 | -0.065 | 0.920 | 3 |
| 00103629 | 0.673 | 0.741 | +0.068 | 0.857 | 1 |
| **mean, 7** | **0.648** | **0.686** | +0.038 | 0.767 | |

Loop vs one-shot W/T/L (|Δ| ≤ 0.02 = tie): 4/1/2.

Per-round keep/reject calls (edits that change aln by more than 0.02): right 23/31 (74%); truly better edits kept 8/12, truly worse rejected 15/19; 9 ties.

Gemini cost: $0.00 (round 0 not included).

## Against the earlier runs (same 7 parts, same round-0 programs)

| loop | keep decision | one-shot | loop final | Δ | W/T/L | calls right |
|---|---|---|---|---|---|---|
| camfree | free-pose silhouettes | 0.648 | 0.643 | -0.005 | 3/1/3 | 61% |
| dbjudge | depth box, old sizes (2 % trim), relief within 0.01 | 0.648 | 0.584 | -0.065 | 3/1/3 | 50% |
| **dbjudge2** | depth box, fixed sizes (no trim), relief within 0.03 | 0.648 | **0.686** | **+0.038** | 4/1/2 | **74%** |

Still wrong: 00016307 (thin plate) - the true shape's box score is 0.785 with the fixed sizes, the one-shot's
0.773, and a thinner/wider edit scored 0.844 and was kept (0.967 -> 0.608). 00094071 - two edits kept by the
relief tie-break lost 0.065. 00103629 - a better edit (0.857) was rejected by the box (0.893 vs 0.981).
7 parts: one run, so the +0.038 is not yet significant.
