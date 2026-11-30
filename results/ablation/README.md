# Synthetic ablation, re-scored with the fixed evaluator (2026-11-30)

All 36 ablation parts, every config of Runs A, B and C, re-scored with `final_eval.py` at commit
`e4d30ca2` (eval3d ray-cast fallback; a mesh is open only if it has boundary edges). This
supersedes the 30-part numbers in `results/run_b` and `results/run_c` for the poster and report.
No model was called; the runs are the existing `runs/2026-11-2*_abl_*` folders.

| file | what |
|---|---|
| `final_eval.csv` / `final_eval.md` | Runs A and B: per-part scores, per-config table, paired deltas (Run A vs `abl_main`, Run B vs `abl_main_s1`) |
| `run_c_final_eval.csv` / `.md` | Run C: `abl_premise_s1` (VLM judge loop) and `abl_self_refine_s1` |
| `best_state.json` | outputting the best-scoring state (GT-free gate score) instead of the last kept one, scored against the GT |
| `cost_quality.json` | numbers behind the cost-vs-quality figure (cadrille re-scored, Carbon 6-part subset) |

## What changed vs the old evaluator

- 6 GT meshes that touch themselves along an edge were wrongly called "open" and left out; all 36 parts now count.
- Part 140600's `abl_no_gate` final was wrongly scored 0 (closed but non-manifold); it now scores 0.650.
- Ray casting is used on 59 of 504 scores (6 parts); `iou_method` says which.

## Headline numbers (mean 3D IoU, 36 parts)

| | IoU | Chamfer ×10³ (median) | $/part |
|---|---|---|---|
| cadrille (round 0) | 0.715 | 10.06 | 0 (local) |
| Self-refine (`abl_self_refine_s1`) | 0.717 | 9.30 | 0.24 |
| VLM judge loop (`abl_premise_s1`) | 0.723 | 9.08 | 0.27 |
| No gate (`abl_no_gate`) | 0.757 | 7.19 | 0.37 |
| Ours, seed 1 (`abl_main_s1`) | 0.792 | 6.76 | 0.41 |

Ours vs cadrille: +0.077, Wilcoxon p = 0.0001, 27 / 6 / 3; +0.235 on the 10 starts below 0.6.

Paired vs the full method (95% bootstrap CI over parts): no edit feedback −0.036 [−0.063, −0.013]
(p 0.002); Gemini writes round 0 −0.040 [−0.071, −0.013]; no gate −0.036 [−0.080, +0.003]
(p 0.20, 10 / 9 / 17); VLM judge loop −0.069 [−0.124, −0.016]; self-refinement −0.075
[−0.131, −0.020]; every other config within ±0.025 with a CI that includes 0.

## Best-scoring state (`best_state.json`)

With the gate on, the last kept state is always the best-scoring one. Where something else decides,
outputting the best-scoring state instead changes the mean over 36 parts:
no gate 0.757 → 0.802, VLM judge loop 0.723 → 0.764, self-refinement 0.717 → 0.763.
On RealCAD it does not help (judge loop, GT poses −0.011; VGGT poses −0.076 on the parts that differ).

## Frontier one-shot (Gemini Carbon), 6 parts only

`runs/2026-11-29_carbon_oneshot12` (6 of 12 planned parts; the rest timed out). On those 6 (harder
than average): cadrille 0.530, Carbon one-shot 0.578 ($0.135/part), VLM judge loop 0.555, ours 0.707.
