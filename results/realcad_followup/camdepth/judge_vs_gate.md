# Judge vs gate on the same edits (runs/*_rc_camdepth_*)

Each built edit's true label is its 3D IoU change against the program it would replace (beneficial > +0.005, harmful < −0.005, else neutral), from the hidden GT, never seen by the loop. **Accuracy** is on the decisive (non-neutral) edits: keep a beneficial one, reject a harmful one. CIs: 95 %, bootstrap over parts.

| config | decider | edits ruled | beneficial / neutral / harmful | keeps | accuracy [95% CI] | harmful kept [CI] | beneficial rejected [CI] |
|---|---|---|---|---|---|---|---|
| rc_camdepth | gate | 212 | 79 / 48 / 85 | 42 % | 77 % [68, 86] | 20 % [11, 30] | 25 % [13, 40] |

## Both deciders on the same edits

Δ accuracy = judge − gate on the decisive edits both ruled on (bootstrap over parts). The disagreements are where the choice of decider matters; each cell is beneficial / neutral / harmful by the true label.

| config | edits both ruled | Δ accuracy (judge − gate) [95% CI] | gate keeps, judge rejects | gate rejects, judge keeps |
|---|---|---|---|---|

Notes: the gate's decision is logged for every arm, so `gate` rows of arms it does not steer (`premise`, `--gate off`) are its shadow decisions on that arm's own edits. Different configs make different edits, so compare deciders within a config, not across rows. In `hybrid` the judge is asked only when the gate keeps an edit or is inconclusive, so its `judge` row there covers that selected subset. Edits whose 3D IoU cannot be computed (open solids) have no label and are left out. RealCAD image-only (`rc_img`) labels are 3D IoU in VGGT's frame, often far off, so most of its edits are neutral; read the `rc_cam` rows.
