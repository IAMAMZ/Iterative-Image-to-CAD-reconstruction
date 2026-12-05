# Gemini 4 Carbon: one-shot + 5 edits (boxsil judge), 2 new parts

`launch.sh` ran 2026-12-05 00:30, sequentially: 00017637, then 00010397. Carbon wrote round 0 itself (no --init);
--judge boxsil, --repairs 0, 64k output cap, 30-min deadline, VERTEX_NO_RETRY=1 (only 429s retried, at most 3 per call).
Score `aln` = 3D IoU after similarity alignment to the GT (`score.py`, analysis only).

| part | Flash one-shot | Flash boxsil final | Flash depth-box final | **Carbon one-shot** | Carbon loop final |
|---|---|---|---|---|---|
| 00017637 | 0.388 | 0.532 | 0.481 | **0.973** | 0.891 |
| 00010397 | 0.458 | 0.730 | 0.690 | **0.953** | (stopped: 4th 429 in round 1) |

00017637, per round (aln; kept program before the round in brackets):

| round | aln | judge | right? |
|---|---|---|---|
| 0 | 0.973 | — | |
| 1 | 0.836 (0.973) | rejected | yes |
| 2 | 0.891 (0.973) | **kept** | no (−0.082) |
| 3 | 0.816 (0.891) | rejected | yes |
| 4 | 0.845 (0.891) | rejected | yes |
| 5 | 0.802 (0.891) | rejected | yes |

- Every Carbon edit made the program worse; the loop's one wrong keep cost 0.08.
- No call hit the output cap or a timeout. Outputs ran 20k–35k tokens a call (two would have been cut off at the old 32k cap).
- 00010397 round 0 shows iou3d=0.000 in the run's own metric (mesh check) but scores 0.953 aln.
- Cost: 00017637 rounds 1–5 $3.37 (logged); round 0 calls are not in the run's cost log.
