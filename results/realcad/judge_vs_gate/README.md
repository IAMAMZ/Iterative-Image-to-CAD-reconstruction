# Judge vs gate on the same edits (runs/*_rc_*)

Each built edit's true label is its 3D IoU change against the program it would replace (beneficial > +0.005, harmful < −0.005, else neutral), from the hidden GT, never seen by the loop. **Accuracy** is on the decisive (non-neutral) edits: keep a beneficial one, reject a harmful one. CIs: 95 %, bootstrap over parts.

| config | decider | edits ruled | beneficial / neutral / harmful | keeps | accuracy [95% CI] | harmful kept [CI] | beneficial rejected [CI] |
|---|---|---|---|---|---|---|---|
| rc_cam/geo | gate | 210 | 83 / 48 / 79 | 39 % | 69 % [60, 76] | 23 % [14, 32] | 40 % [29, 51] |
| rc_cam/premise | gate | 210 | 86 / 42 / 82 | 39 % | 69 % [59, 78] | 23 % [13, 34] | 38 % [26, 51] |
| rc_cam/premise | judge | 210 | 86 / 42 / 82 | 46 % | 64 % [55, 71] | 33 % [25, 41] | 40 % [27, 53] |
| rc_img/geo | gate | 260 | 32 / 191 / 37 | 27 % | 67 % [53, 80] | 14 % [4, 25] | 56 % [37, 73] |
| rc_img/premise | gate | 219 | 22 / 167 / 30 | 41 % | 60 % [38, 78] | 37 % [16, 62] | 45 % [23, 69] |
| rc_img/premise | judge | 219 | 22 / 167 / 30 | 45 % | 62 % [47, 75] | 43 % [23, 67] | 32 % [12, 53] |

## Both deciders on the same edits

Δ accuracy = judge − gate on the decisive edits both ruled on (bootstrap over parts). The disagreements are where the choice of decider matters; each cell is beneficial / neutral / harmful by the true label.

| config | edits both ruled | Δ accuracy (judge − gate) [95% CI] | gate keeps, judge rejects | gate rejects, judge keeps |
|---|---|---|---|---|
| rc_cam/premise | 210 | -5 pts [-17, +6] | 36: 19 / 5 / 12 | 50: 18 / 12 / 20 |
| rc_img/premise | 219 | +2 pts [-22, +31] | 49: 4 / 37 / 8 | 57: 7 / 40 / 10 |

Notes: the gate's decision is logged for every arm, so `gate` rows of arms it does not steer (`premise`, `--gate off`) are its shadow decisions on that arm's own edits. Different configs make different edits, so compare deciders within a config, not across rows. In `hybrid` the judge is asked only when the gate keeps an edit or is inconclusive, so its `judge` row there covers that selected subset. Edits whose 3D IoU cannot be computed (open solids) have no label and are left out. RealCAD image-only (`rc_img`) labels are 3D IoU in VGGT's frame, often far off, so most of its edits are neutral; read the `rc_cam` rows.
