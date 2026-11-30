# Run C results: is the gate needed, and can a VLM judge replace it? (E1, E1b)

Two baselines on the 36 ablation parts (`data/fusion360/ablation.txt`), paired with Run B's `main_s1`:

- **premise (E1):** the same loop, but a VLM judge decides each edit instead of the geometric gate. It sees only the target and its own render. It gets no residuals, but keeps the kernel notes and the attempt memory, with the judge's reasons.
- **self_refine (E1b):** Flash editing its own program with no gate, no residuals, no kernel notes and no attempt memory. Every edit is kept.

Settings: as `main_s1`. Seed 1, gemini-3.8-flash, `VERTEX_THINKING_LEVEL=medium`, 6 rounds, the same cadrille start (round-0 IoU identical to `main_s1`'s wherever it is computed), the same Mac. The runs went on 2026-11-29 (`bash run_b.sh c`) and cost $18.33 in all.

Scores: `uv run python final_eval.py --glob 'runs/*_abl_*'` re-scores every final program against the hidden GT. `uv run python judge_vs_gate.py --glob 'runs/*_abl_*'` labels every edit by its true 3D IoU change.

- **30 of the 36 parts have an IoU**, the same 6 open-GT parts as in Run B.
- **The rescoring matches the run logs exactly** (max difference 0 over 263 parts).
- **No final solid of E1 or E1b is open.**

Files in this folder:
- `final_eval.md` and `final_eval.csv`: every config on this machine (Run B's and Run C's), one row per config and part.
- `judge_vs_gate.md` and `judge_vs_gate.csv`: one row per built edit, with the gate's decision, the judge's decision (where asked) and the true label.

## Main numbers (3D IoU, the 30 parts with an IoU)

| config | what changes | mean IoU | vs cadrille start (0.732) [95% CI], Wilcoxon p | parts better / worse than start | $/part |
|---|---|---|---|---|---|
| **main_s1** (Run B) | cadrille start + geo loop + gate | **0.812** | **+0.080** [+0.019, +0.142], p = 0.0003 | 23 / 2 | 0.41 |
| no_gate (Run B) | keep every edit | 0.744 | +0.012 [−0.051, +0.073], p = 0.24 | 18 / 9 | 0.37 |
| premise (E1) | VLM judge instead of the gate, no residuals | 0.743 | +0.011 [−0.041, +0.069], p = 0.72 | 9 / 8 | 0.27 |
| self_refine (E1b) | no gate, residuals, kernel notes or memory | 0.739 | +0.006 [−0.038, +0.052], p = 0.71 | 12 / 10 | 0.24 |

Paired against main_s1 (a tie is |ΔIoU| ≤ 0.005). Holm is over the 7 comparisons with main_s1 on this machine (Run B's 5 and these 2):

| config | mean ΔIoU [95% CI] | W / T / L | Wilcoxon p | Holm p |
|---|---|---|---|---|
| premise | −0.069 [−0.131, −0.007] | 4 / 8 / 18 | 0.0025 | 0.017 |
| self_refine | −0.074 [−0.136, −0.011] | 5 / 8 / 17 | 0.0063 | 0.038 |
| gemini (Run B) | −0.033 [−0.064, −0.006] | 6 / 9 / 15 | 0.023 | 0.12 |
| no_gate (Run B) | −0.068 [−0.130, −0.015] | 7 / 8 / 15 | 0.043 | 0.17 |

premise vs self_refine: +0.004 [−0.021, +0.029], 11 / 11 / 8, p = 0.65. self_refine vs no_gate: −0.005 [−0.066, +0.051], 11 / 7 / 12, p = 0.89.

Mean final IoU by cadrille's starting IoU:

| start | n | cadrille | main_s1 | no_gate | premise | self_refine |
|---|---|---|---|---|---|---|
| low (< 0.6) | 7 | 0.343 | **0.615** | 0.411 | 0.381 | 0.367 |
| mid (0.6–0.9) | 15 | 0.792 | 0.819 | 0.793 | 0.793 | 0.794 |
| high (> 0.9) | 8 | 0.962 | 0.973 | 0.943 | 0.967 | 0.961 |

How the runs ended (36 parts each):

| config | mean rounds run | stopped early on NO_CHANGE |
|---|---|---|
| main_s1 | 5.2 | 13 |
| no_gate | 5.6 | 7 |
| premise | 3.7 | 24 |
| self_refine | 3.8 | 21 |

## Judge vs gate on the same edits

Every edit's true label is its 3D IoU change against the program it would replace: beneficial above +0.005, harmful below −0.005, neutral otherwise. The gate's decision is logged for every arm, so on the premise run both deciders ruled on the same 89 edits. Accuracy is on the decisive (non-neutral) edits. CIs are 95 %, from a bootstrap over parts.

| decider (premise run, 89 edits: 34 beneficial / 23 neutral / 32 harmful) | keeps | accuracy [CI] | harmful kept [CI] | beneficial rejected [CI] |
|---|---|---|---|---|
| geometric gate (shadow) | 48 % | **89 %** [82, 96] | **12 %** [3, 23] | 9 % [0, 22] |
| VLM judge (decided) | 56 % | 65 % [54, 77] | 47 % [28, 65] | 24 % [10, 39] |

- **The judge is 24 points less accurate on the same edits** [−38, −10].
- **Where they disagreed, the gate was nearly always right.** The judge vetoed 13 edits the gate would have kept: 8 beneficial, 5 neutral, none harmful. It kept 20 edits the gate would have rejected: 11 harmful, 6 neutral, 3 beneficial.
- **The same holds in Run A's `hybrid`** (judge asked only when the gate keeps or is inconclusive, 65 edits): judge − gate −20 points [−34, −2]. Of 18 gate-kept edits the judge vetoed, 11 were beneficial, 6 neutral and 1 harmful. This comes from `judge_vs_gate.py --glob 'runs/*_abl_hybrid*'` on the machine that ran it.
- **The gate's accuracy is stable across all 8 configs on this machine (80–89 %)**, including its shadow decisions on edits it did not steer (premise 89 %, self_refine 88 %).

## Findings

These come from one seed (seed 1).

1. **Without the gate, Flash's loop does not improve on cadrille's start.** self_refine gains +0.006, premise +0.011 and no_gate +0.012, none significant. main_s1 gains +0.080. On the 7 parts cadrille fails on (start < 0.6), only main_s1 repairs them: 0.615, against 0.37–0.41 for the other three.
2. **A VLM judge is no substitute for the gate.** premise ends level with self_refine (+0.004 [−0.021, +0.029]), and both are below main_s1 after Holm. On the same edits the judge is right 65 % of the time against the gate's 89 %, and it keeps about half of the harmful edits.
3. **The residuals keep the model working; the gate turns that work into progress.** Without residuals, Flash replies NO_CHANGE sooner: 24 of 36 premise and 21 of 36 self_refine runs stop early, against 13 for main_s1. no_gate sees the residuals and keeps editing (7 early stops), but with every edit kept it ends level with self_refine (−0.005 [−0.066, +0.051]).
4. **The two baselines are cheaper only because they stop sooner:** $0.27 and $0.24 per part, against $0.41 for main_s1. The extra $0.14–0.17 per part buys +0.07 IoU.

## Re-running

```bash
bash run_b.sh c                                        # E1 + E1b, seed 1, 3 lanes (SEED=0 for the other machine)
uv run python final_eval.py --glob 'runs/*_abl_*' --out runs/ablation_final_c
uv run python judge_vs_gate.py --glob 'runs/*_abl_*' --out runs/judge_vs_gate
```
