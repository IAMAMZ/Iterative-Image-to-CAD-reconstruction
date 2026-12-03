# Judge benchmark: pair decisions against the true 3D IoU

Programs: every saved program with a known true score (aln = 3D IoU after a similarity alignment to the GT CAD): the 2026-12-02 GT-free loops and the GT-fit loop (results/camfit_rescore), the --camfree loop (results/camfree), and the one-shots (results/oneshot_box). Every program of a part is judged against ONE target: the newest masks and depth, data/generated/targets/realcad_test50_v2_pc/<part>.

529 programs, 50 parts (loop camfree: 45, loop gtfree_pc: 107, loop gtfree_vggt: 100, loop pair_vggt_signed: 82, one-shot depthview: 98, one-shot hull: 97).
Pairs within 0.02 of each other are skipped. Design half: 25 parts; test half: 25.

| judge | test: right pairs (mean over parts) | test: weighted by IoU gap | design: right pairs | all parts | parts / pairs (all) |
|---|---|---|---|---|---|
| sil_any | **53.6%** | 54.7% | 61.1% | 57.4% | 47 / 7489 |
| sil_face | **54.4%** | 56.6% | 67.3% | 61.0% | 47 / 7489 |
| depthbox | **60.5%** | 62.6% | 50.2% | 55.3% | 47 / 7489 |
| relief | **58.0%** | 59.3% | 59.3% | 58.7% | 47 / 7489 |
| sil_face + 0.25 x depthbox | **57.0%** | 58.1% | 65.5% |  |  |
| sil_face + 0.25 x relief | **56.3%** | 57.2% | 67.9% |  |  |

50% = a coin flip. Combinations add within-part standardised scores; the weight was chosen on the design half only, so the test column is the fair one for them.

## By kind of part (all parts, single judges)

| judge | loop parts (many programs each) | one-shot-only parts (4 programs each) |
|---|---|---|
| sil_any | 53.4% (8 parts, 7293 pairs) | 58.2% (39 parts, 196 pairs) |
| sil_face | 56.0% (8 parts, 7293 pairs) | 62.0% (39 parts, 196 pairs) |
| depthbox | 76.1% (8 parts, 7293 pairs) | 51.0% (39 parts, 196 pairs) |
| relief | 61.0% (8 parts, 7293 pairs) | 58.2% (39 parts, 196 pairs) |

## Per loop part (all pairs of that part)

| part | programs | pairs | sil_any | sil_face | depthbox | relief |
|---|---|---|---|---|---|---|
| 00015400 | 53 | 1303 | 45% | 46% | 84% | 54% |
| 00016307 | 44 | 855 | 36% | 44% | 63% | 61% |
| 00017284 | 51 | 1120 | 46% | 43% | 87% | 70% |
| 00020942 | 43 | 767 | 63% | 60% | 96% | 39% |
| 00050635 | 42 | 815 | 53% | 54% | 85% | 75% |
| 00051954 | 43 | 792 | 38% | 53% | 62% | 47% |
| 00094071 | 40 | 634 | 66% | 68% | 48% | 69% |
| 00103629 | 49 | 1007 | 80% | 81% | 84% | 74% |

## Reading (2026-12-03, lightest search)

- Where a part has many programs (the 8 loop parts, 97% of all pairs), the camera-free depth box is by far the
  best judge: 76% right, ahead of every outline judge on 7 of 8 parts (84-96% on four). The outline judges are near
  or below a coin flip there (53-56%); the face limit helps only a little (+3 points); relief is in between (61%).
- The 39 parts with only one-shots have 4 programs each (196 decisive pairs in all): too few to rank judges. The
  depth box cannot help on the one-shots that were prompted with the depth sizes (45%): they already match it.
- The headline table averages per part, so the 39 small parts dominate it, and the design/test split puts 4 loop
  parts in each half: its numbers (and the combination weights tuned on it) are mostly noise. Read the loop-part rows.
- The depth box only checks overall proportions; it cannot see holes, pockets or steps. A judge for those still
  needs the outlines or the relief.
