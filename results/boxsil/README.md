# Live loop with the box + outline judge (boxsil), 50 parts

`refine.py --camfree --judge boxsil` keeps an edit iff Δbox + 2 × Δoutline (face-resting poses, tilt ≤ 10°) > 0.
This is the best rule on the loops' real decisions (results/judge_bench/combo_variants.md). Same starting programs as
the depth-box loop (init49 = init_r0 + init42), 6 rounds, Gemini 3.8 Flash (`launch.sh`). 00020942 skipped (its saved
program never builds). Gemini cost about $18.10 (1.85 M input, 4.46 M output tokens).

- scores.md / scores.csv: per part, one-shot vs loop final, and the per-round calls (results/dbjudge/evaluate.py boxsil)
- compare.md: per part vs the depth-box loop, same starts (compare.py)

## Result (45 parts that are watertight in all three)

| | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot | keep/reject calls right |
|---|---|---|---|---|
| one-shot | 0.676 | | | |
| depth box loop | 0.713 | +0.037 ± 0.021 | 22/10/13 | 98/164 (60%) |
| boxsil | 0.708 | +0.032 ± 0.013 | 18/20/7 | 112/145 (77%) |

- The calls are much better: truly worse edits rejected 83/94 (depth box 63/89), truly better kept 29/51 (35/75).
- The final score is the same: boxsil − depth box = −0.005 ± 0.017 per part (W/T/L 18/11/16).
- boxsil is safer: half the spread, and 7 parts lost vs 13. It is more cautious: 22 ties, and it missed a few large
  gains the depth-box loop got (00051954, 00101787, 00015793, 00007186: +0.2 to +0.45 there). Those are different
  Gemini edits in each run (sampling), so per-part differences are partly Gemini noise, not the judge.
- Only 51 of 196 decisive edits were truly better (26 %). The judge is no longer the main limit; Gemini's edits are.
