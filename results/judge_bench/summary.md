# Judge benchmark, everything together

Judge benchmark, everything together (2026-12-03): the original programs (programs.csv, depth box re-scored with the fixed sizes in rebox.csv, chamfer in chamfer.csv) plus today's depth-box loops (new_programs.csv, extend.py). Programs with aln = 0 (not watertight) are left out. Judges (higher = better, all GT-free):   box        depth-box proportions, fixed sizes (no 2 % trim)   relief     program depth vs photo depth at the face-resting poses (lightest search)   sil_face   outline at per-view poses resting on a face (lightest search)   sil_any    outline at per-view free poses (lightest search)   chamfer    depth chamfer, photo -> program + program's closest 1/3 -> photo (data/chamfer_judge.py) 

882 programs, 49 parts (loop: 334, loop dbjudge: 49, loop dbjudge2: 47, loop dbjudge42: 268, one-shot: 184).

## 1. All pairs of programs of the same part (share ordered right, mean over parts)

| parts | programs | pairs | depth box | relief | outline, on a face | outline, any pose | chamfer + closest 1/3 |
|---|---|---|---|---|---|---|---|
| 8 parts of the first loops | 461 | 11819 | 79.0% | 60.7% | 58.2% | 55.2% | 59.9% |
| 41 other parts (now with the dbjudge42 loop) | 421 | 1533 | 70.3% | 61.9% | 68.0% | 62.7% | 43.8% |
| all 49 parts | 882 | 13352 | 71.8% | 61.7% | 66.4% | 61.5% | 46.5% |

## 2. By the pair's lower box score (all 49 parts, pairs pooled)

| lower box score | pairs | depth box | relief | outline, on a face | outline, any pose | chamfer + closest 1/3 |
|---|---|---|---|---|---|---|
| 0.00-0.60 | 4139 | 89% | 71% | 56% | 55% | 84% |
| 0.60-0.70 | 2882 | 86% | 61% | 61% | 57% | 55% |
| 0.70-0.80 | 2562 | 78% | 57% | 64% | 56% | 43% |
| 0.80-0.85 | 1061 | 74% | 58% | 55% | 54% | 47% |
| 0.85-0.90 | 1229 | 61% | 62% | 61% | 58% | 38% |
| 0.90-0.95 | 1289 | 49% | 53% | 54% | 52% | 42% |
| 0.95-1.00 | 190 | 62% | 68% | 76% | 67% | 68% |

## 3. The loops' real decisions (program kept so far vs that round's edit; 303 decisive, 29 runs, 45 parts)

## 3a. By edits kept before this round

| kept before | decisions | edit truly better | depth box | relief | outline, on a face | outline, any pose | chamfer + closest 1/3 | the loop's own call |
|---|---|---|---|---|---|---|---|---|
| 0 | 127 | 47% | 68% | 57% | 69% | 64% | 50% | 59% |
| 1 | 93 | 54% | 69% | 57% | 76% | 64% | 49% | 59% |
| 2 | 56 | 57% | 63% | 54% | 65% | 47% | 50% | 54% |
| 3+ | 27 | 37% | 70% | 59% | 50% | 46% | 52% | 59% |
| all | 303 | 50% | 68% | 56% | 68% | 59% | 50% | 58% |

## 3b. By round

| round | decisions | edit truly better | depth box | relief | outline, on a face | outline, any pose | chamfer + closest 1/3 | the loop's own call |
|---|---|---|---|---|---|---|---|---|
| 1 | 68 | 47% | 68% | 53% | 72% | 65% | 44% | 60% |
| 2 | 56 | 52% | 63% | 61% | 73% | 68% | 59% | 62% |
| 3 | 53 | 53% | 67% | 58% | 67% | 59% | 47% | 57% |
| 4 | 41 | 56% | 80% | 49% | 73% | 62% | 59% | 54% |
| 5 | 44 | 48% | 59% | 55% | 60% | 51% | 45% | 50% |
| 6 | 41 | 46% | 71% | 63% | 62% | 44% | 46% | 63% |
| all | 303 | 50% | 68% | 56% | 68% | 59% | 50% | 58% |

## 3c. By the loop's own judge

| loop judged by | decisions | edit truly better | depth box | relief | outline, on a face | outline, any pose | chamfer + closest 1/3 | the loop's own call |
|---|---|---|---|---|---|---|---|---|
| camera gate | 91 | 59% | 75% | 58% | 64% | 54% | 59% | 55% |
| outline (free pose) | 28 | 50% | 70% | 50% | 79% | 57% | 43% | 61% |
| depth box | 184 | 46% | 64% | 57% | 69% | 62% | 46% | 59% |
