# Box + outline: more variations, on the loops' real decisions

More variations of box + outline on the loops' real decisions (as combo_decisions.py; same 303 decisive decisions, leave-one-part-out tuning, pooled accuracy). Every judge's change is in units of that judge's spread over the part's programs (z) unless noted. Also scored on ALL pairs of the benchmark (summary.py section 1, mean over parts) with the weights tuned on the decisions, as a check that a rule is not fit to the decisions only. 

303 decisive decisions with all five judges, 45 parts; 13352 decisive pairs for the check.

| rule | decisions, held out | in-sample best | wins / losses vs baseline (same decisions) | all pairs, setting chosen on the decisions |
|---|---|---|---|---|
| box | 66.3% | 66.3% | 9 / 32 | 71.4% |
| box + w outline (z, per part) [baseline] | 73.9% | 73.9% at 0.25 | - | 73.0% |
| box + w outline (raw differences) | 73.6% | 74.3% at 2 | 12 / 13 | 72.1% |
| box + w outline (z over all parts) | 71.9% | 73.6% at 1.0 | 3 / 9 | 71.4% |
| box + w outline (rank within part) | 67.0% | 71.0% at 0.05 | 2 / 23 | 72.2% |
| box + w outline-any-pose | 70.0% | 72.3% at 0.15 | 11 / 23 | 71.1% |
| box + w (both outlines averaged) | 70.3% | 73.3% at 1.0 | 7 / 18 | 70.4% |
| box + 0.25 outline + v relief | 72.6% | 73.9% at 0.0 | 1 / 5 | 73.0% |
| box + 0.25 outline + v chamfer | 73.9% | 73.9% at 0.0 | 0 / 0 | 73.0% |
| box + 0.25 outline + v outline-any | 72.9% | 73.9% at 0.0 | 0 / 3 | 73.0% |
| w by stage (0-1 kept / 2+ kept) | 71.0% | 73.9% at 0.25/0.25 | 0 / 9 | n/a |
| w by box level (kept program's box < / >= 0.85) | 71.9% | 73.9% at 0.25/0.25 | 0 / 6 | 73.0% |
| baseline, keep only if sum > t | 73.9% | 73.9% at 0.0 | 0 / 0 | 73.0% |
| baseline, keep if sum > -t (lenient) | 73.9% | 73.9% at 0.0 | 0 / 0 | 73.0% |

## Logistic regression on the judges' changes (leave-one-part-out)

| features | decisions, held out | weights on all decisions (intercept) |
|---|---|---|
| z_box, z_sil_face | 71.3% | {'z_box': 0.99, 'z_sil_face': 1.06} (0.16) |
| z_box, z_sil_face, z_sil_any, z_relief, z_chamfer | 71.0% | {'z_box': 1.07, 'z_sil_face': 1.07, 'z_sil_any': -0.1, 'z_relief': 0.27, 'z_chamfer': -0.24} (0.2) |
| z_box, z_sil_face, d_box, d_sil_face | 71.3% | {'z_box': 0.87, 'z_sil_face': 1.05, 'd_box': 1.26, 'd_sil_face': 0.18} (0.16) |
