# Judge vs gate on the same edits (runs/*_abl_*)

Each built edit's true label is its 3D IoU change against the program it would replace (beneficial > +0.005, harmful < −0.005, else neutral), from the hidden GT, never seen by the loop. **Accuracy** is on the decisive (non-neutral) edits: keep a beneficial one, reject a harmful one. CIs: 95 %, bootstrap over parts.

| config | decider | edits ruled | beneficial / neutral / harmful | keeps | accuracy [95% CI] | harmful kept [CI] | beneficial rejected [CI] |
|---|---|---|---|---|---|---|---|
| abl_gemini | gate | 161 | 75 / 34 / 52 | 50 % | 88 % [83, 94] | 10 % [2, 18] | 13 % [6, 22] |
| abl_main_s1 | gate | 155 | 55 / 30 / 70 | 39 % | 87 % [80, 93] | 10 % [3, 19] | 16 % [6, 27] |
| abl_no_gate | gate | 167 | 72 / 37 / 58 | 51 % | 85 % [79, 92] | 17 % [9, 25] | 12 % [6, 20] |
| abl_one_view | gate | 152 | 58 / 34 / 60 | 40 % | 86 % [75, 94] | 7 % [2, 13] | 22 % [8, 38] |
| abl_patience1 | gate | 172 | 51 / 43 / 78 | 30 % | 80 % [72, 87] | 10 % [4, 18] | 35 % [22, 48] |
| abl_patience2 | gate | 176 | 53 / 43 / 80 | 35 % | 87 % [81, 93] | 9 % [3, 15] | 19 % [10, 28] |
| abl_premise_s1 | gate | 89 | 34 / 23 / 32 | 48 % | 89 % [82, 96] | 12 % [3, 23] | 9 % [0, 22] |
| abl_premise_s1 | judge | 89 | 34 / 23 / 32 | 56 % | 65 % [54, 77] | 47 % [28, 65] | 24 % [10, 39] |
| abl_self_refine_s1 | gate | 90 | 32 / 32 / 26 | 42 % | 88 % [79, 96] | 8 % [0, 19] | 16 % [0, 31] |

## Both deciders on the same edits

Δ accuracy = judge − gate on the decisive edits both ruled on (bootstrap over parts). The disagreements are where the choice of decider matters; each cell is beneficial / neutral / harmful by the true label.

| config | edits both ruled | Δ accuracy (judge − gate) [95% CI] | gate keeps, judge rejects | gate rejects, judge keeps |
|---|---|---|---|---|
| abl_premise_s1 | 89 | -24 pts [-38, -10] | 13: 8 / 5 / 0 | 20: 3 / 6 / 11 |

Notes: the gate's decision is logged for every arm, so `gate` rows of arms it does not steer (`premise`, `--gate off`) are its shadow decisions on that arm's own edits. Different configs make different edits, so compare deciders within a config, not across rows. In `hybrid` the judge is asked only when the gate keeps an edit or is inconclusive, so its `judge` row there covers that selected subset. Edits whose 3D IoU cannot be computed (open solids) have no label and are left out.
