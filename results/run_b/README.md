# Run B results (ablation half B, final)

The 6 required configs of runbook B were run on the 36 ablation parts (`data/fusion360/ablation.txt`).
Settings: one seed, gemini-3.8-flash, `VERTEX_THINKING_LEVEL=medium`, 6 rounds, on a Mac.
The runs went from 2026-11-27 to 2026-11-28 and cost $83.49 in all.

Scores come from `final_eval.py` (`uv run python final_eval.py --out runs/ablation_final_b`). It re-scores every final program against the hidden GT.

- **30 of the 36 parts have an IoU.** 6 parts have an open GT mesh: `22624_7af10d7d_0008`, `23093_e3cd7cbe_0000`, `24425_0dc4b306_0000`, `54360_db08c779_0014`, `69739_d92d72d2_0000` and `83374_f47c70a0_0000`. They still count for Chamfer.
- **The rescoring matches the run logs exactly** (max difference 0 over 197 parts).
- **One final solid is open.** no_gate's `140600_a065e504_0004` scores IoU 0.

Files in this folder:
- `final_eval.md` and `final_eval.csv`: the raw output, one row per config and part.

## Main numbers (3D IoU, the 30 parts with an IoU)

| config | what changes | mean IoU | vs cadrille start (0.732) [95% CI], Wilcoxon p | parts better / worse than start | $/part |
|---|---|---|---|---|---|
| **main_s1** | cadrille start + geo loop + gate | **0.812** | **+0.080** [+0.019, +0.142], p = 0.0003 | 23 / 2 | 0.41 |
| gemini | no cadrille: Gemini writes round 0 | 0.779 | +0.047 [-0.033, +0.127], p = 0.045 | 27 / 0 (vs its own start, 0.558) | 0.39 |
| one_view | only the worst view each round | 0.813 | +0.081 [+0.035, +0.135], p = 0.0005 | 19 / 2 | 0.34 |
| no_gate | keep every edit | 0.744 | +0.012 [-0.051, +0.073], p = 0.24 | 18 / 9 | 0.37 |
| patience1 | explore 1 round past a rejected edit | 0.818 | +0.086 [+0.028, +0.157], p = 0.001 | 19 / 3 | 0.40 |
| patience2 | explore 2 rounds | 0.811 | +0.078 [+0.021, +0.139], p = 0.0005 | 21 / 2 | 0.41 |

Paired against main_s1 (from `final_eval.md`; a tie is |ΔIoU| ≤ 0.005):

| config | mean ΔIoU [95% CI] | W / T / L | Wilcoxon p |
|---|---|---|---|
| gemini | -0.033 [-0.064, -0.006] | 6 / 9 / 15 | 0.023 |
| no_gate | -0.068 [-0.130, -0.015] | 7 / 8 / 15 | 0.043 |
| one_view | +0.001 [-0.024, +0.033] | 10 / 6 / 14 | 0.45 |
| patience1 | +0.006 [-0.019, +0.034] | 9 / 12 / 9 | 0.90 |
| patience2 | -0.002 [-0.019, +0.016] | 8 / 14 / 8 | 0.65 |

Mean final IoU by cadrille's starting IoU:

| start | n | cadrille | main_s1 | gemini | one_view | no_gate | patience1 | patience2 |
|---|---|---|---|---|---|---|---|---|
| low (< 0.6) | 7 | 0.343 | 0.615 | 0.604 | 0.597 | 0.411 | 0.636 | 0.610 |
| mid (0.6–0.9) | 15 | 0.792 | 0.819 | 0.763 | 0.830 | 0.793 | 0.822 | 0.821 |
| high (> 0.9) | 8 | 0.962 | 0.973 | 0.962 | 0.970 | 0.943 | 0.970 | 0.968 |

The edit counts come from each run's `results/edits.csv`, using the per-step logged 3D IoU on 33 parts:

| config | edits kept | kept but hurt 3D IoU | rejected | rejected but would have helped |
|---|---|---|---|---|
| main_s1 | 65 | 7 (11%) | 108 | 9 |
| gemini | 96 | 5 (5%) | 88 | 10 |
| one_view | 65 | 4 (6%) | 105 | 13 |
| no_gate | 200 | 60 (30%) | 0 | – |
| patience1 | 55 | 9 (16%) | 140 | 19 |
| patience2 | 70 | 7 (10%) | 128 | 11 |

## Findings

These come from one seed. The seed-noise floor still needs half A's `abl_main` (seed 0), which has the same settings and a different seed.

1. **The loop improves cadrille significantly, most where cadrille fails.** It gains +0.080 IoU (p = 0.0003) and makes only 2 of 30 parts worse. The gain is +0.27 on low-start parts, +0.03 on mid and +0.01 on high. It repairs failures much more than it polishes good parts.
2. **The measured gate is what makes the loop work.** Without it the gain over cadrille is not significant (+0.012, p = 0.24), and the result is -0.068 vs main_s1 (p = 0.043). no_gate also ends below cadrille's start on 9 parts. 30% of its kept edits hurt 3D IoU, against 11% with the gate. Its large losses include `43529_4804941b_0002` (0.932 → 0.696), `38675_6e07d74b_0004` (0.571 → 0.254) and `24849_f328b6fc_0001` (0.601 → 0.341). On low-start parts no_gate gets 0.411, against 0.615 with the gate. The 6-part batch 1 had shown no_gate level with main_s1, so small samples misled here.
3. **cadrille's start matters.** Gemini writing round 0 itself ends -0.033 below cadrille + loop (p = 0.023). Most of the gap is on mid-start parts (0.763 vs 0.819). Gemini-only is still a strong baseline: it improves on its own start on 27 parts and makes none worse.
4. **One view matches four views on average at about 17% lower cost** ($0.34 vs $0.41 per part, about 10 vs 13 min per part). The difference is +0.001, p = 0.45. Four views do somewhat better on hard parts (low-start: 0.615 vs 0.597) and win more head-to-heads (14 vs 10). Under this 4-camera rig the views are largely redundant. One view sometimes stops with "no change" when its own view looks fine.
5. **Patience does not help.** The differences are +0.006 and -0.002, mostly ties (12 and 14 of 30). Exploring past a rejected edit finds more good edits that were rejected, but it also keeps more harmful ones (16%). The strict keep-only-measured-gains rule is as good. This is a clean negative result.
6. **There is a systematic blind spot: hidden geometry.** `30435_c97330d2_0012` is a long square bar with a start IoU of 0.887. It ends lower in every config: main_s1 0.396, patience2 0.476, no_gate 0.623, patience1 0.672, one_view 0.745. Gemini makes the bar a hollow tube. From outside a tube looks identical, so the silhouette and depth check scores it higher and the gate keeps it. This is the only big loss with the gate on. It motivates a volume check or the hybrid VLM review (half A).

## Comparing with published numbers

These numbers are not directly comparable with published results such as cadrille at 77.6 on Fusion360 or CADReasoner at 83.1:
- **The parts are stratified by cadrille's IoU.** They come from the same Fusion360 reconstruction test split, but a third of them have a cadrille IoU below 0.6.
- **cadrille scores lower here.** It averages 0.732 on these 30 parts.
- **CADReasoner's input differs.** It refines against a given 3D shape; we use images and cameras only.

The fair claim is the gain over cadrille on the same parts. For comparison, CADReasoner reports +5.5 points with 3D input.

## How the runs are laid out (for anyone re-running final_eval)

A config's 36 parts are spread over up to three folders, which `final_eval.py` merges:
- `runs/<date>_abl_<id>`: batch 1, 6 parts (`data/fusion360/ablation_batch1.txt`).
- `abl_<id>_part2`: batch 2, the other 30 parts.
- `abl_<id>_part3`: reruns of parts lost while the renderer was down.

Renderer-damaged copies of parts that were later rerun were moved to `runs/_damaged/` so they don't get merged. The run folders are not in git; ask Miran for the zip (510 MB).

## Renderer outages on macOS (fixed in this PR)

On macOS pyrender gets its GL context through the window server. With the display asleep or the lid closed, every render fails with `IndexError: list index out of range`. Before this fix, that crash was sent to Gemini as a program error to repair, or the part was skipped. The display slept on 2026-11-27 16:01–16:09 and the lid was closed on 2026-11-28 02:14–10:36.

The affected parts were moved aside and rerun as `_part3`, and the reruns had no renderer errors. Linux (EGL) is not affected. If half A ran on a Mac, check its logs for `list index out of range`.
