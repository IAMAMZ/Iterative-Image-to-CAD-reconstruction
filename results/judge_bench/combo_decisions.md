# Depth box + outline on the loops' real decisions

Depth box + outline (resting on a face) on the loops' REAL decisions (summary.py section 3: the program kept so far vs that round's edit; decisive only). A rule says keep or reject; right = keep iff the edit is truly better.    box            keep iff box rises   outline        keep iff the face-resting outline score rises   sum w          keep iff dbox/sd_box + w * doutline/sd_outline > 0 (sd = spread of that judge over the part's                  programs, GT-free)   box, else outline (m)   the box decides when |dbox| > m, otherwise the outline   both agree     keep only if both rise (conservative)   either         keep if either rises Tuned rules (w, m): chosen on the other parts, tested on the held-out part (leave-one-part-out over all parts with decisions); in-sample best in brackets. Accuracy pooled over decisions, +- its standard error. 

303 decisive decisions, 45 parts, 29 runs.

| rule | all decisions (303) | edits kept before: 0-1 (220) | edits kept before: 2+ (83) | loops judged by the depth box (184) | other loops (119) |
|---|---|---|---|---|---|
| box | 66% ±3% | 66% ±3% | 66% ±5% | 62% ±4% | 72% ±4% |
| outline | 68% ±3% | 71% ±3% | 60% ±5% | 69% ±3% | 66% ±4% |
| sum w | 72% ±3% [74% at 0.25] | 70% ±3% [75% at 0.25] | 69% ±5% [72% at 0.25] | 72% ±3% [73% at 0.25] | 67% ±4% [75% at 0.25] |
| box, else outline (m) | 71% ±3% [73% at 0.01] | 67% ±3% [74% at 0.01] | 69% ±5% [71% at 0.01] | 69% ±3% [72% at 0.01] | 70% ±4% [76% at 0.08] |
| both agree | 65% ±3% | 66% ±3% | 63% ±5% | 64% ±4% | 67% ±4% |
| either | 69% ±3% | 71% ±3% | 64% ±5% | 67% ±3% | 71% ±4% |

Paired check, box vs sum w = 0.25 on the same 303 decisions: the sum is right where the box is wrong 32 times,
the box right where the sum is wrong 9 times (sign test p = 0.0004; w = 0.25 is also what the held-out
tuning picks for almost every part, and an interior optimum of the grid 0.05-3).
