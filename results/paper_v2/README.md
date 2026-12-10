# GT-free v2 block for the paper (2026-12-09)

New GT-free loops (camera-free judge, `results/boxsil`, `results/vlmjudge`) scored with the paper's evaluator
(`realcad_eval.py`) on the paper's 48 evaluation parts (`data/realcad/test50_eval.txt`; pilots 00000797 and
00007186 left out). Both loops start from the same Gemini 3.8 Flash one-shot per part (`results/boxsil/init49`),
which is NOT the paper's Table 4 one-shot (new SAM masks, re-run VGGT, consistency-picked cameras
`realcad_test50_v2_pc`, hull-box prompt). 00020942: that one-shot never built, so it scores 0 in every row (IR 2.1%).

Reproduce:

    python realcad_eval.py --glob "runs/*_boxsil_part*"   --out results/paper_v2/eval_boxsil   [--repair --out ..._repair]
    python realcad_eval.py --glob "runs/*_vlmjudge_part*" --out results/paper_v2/eval_vlmjudge [--repair --out ..._repair]

(The evaluator lists vlmjudge with n = 47 since 00020942 is missing there; below it counts as 0, n = 48.)

## Table 4 block: "Image-only cameras v2, camera-free judge (exploratory, after the pre-registered study)"

| Method | n | Aligned IoU, strict [95% CI] | median | Aligned IoU, repair | Unit-cube IoU | Chamfer (median) | IR | $/part |
|---|---|---|---|---|---|---|---|---|
| Flash one-shot (v2), = round 0 | 48 | 0.638 [0.566, 0.701] | 0.689 | 0.668 | 0.562 | 0.0014 | 2.1% | $0.09 |
| VLM judge, final | 48 | 0.618 [0.545, 0.686] | 0.698 | 0.665 | 0.481 | 0.0014 | 2.1% | $0.42 |
| Ours, camera-free judge (boxsil), final | 48 | 0.652 [0.578, 0.718] | 0.729 | 0.702 | 0.587 | 0.0012 | 2.1% | $0.45 |

Target-frame IoU: leave "–" (the v2 registration is degenerate on several parts and the judge is camera-free).
Repair = the paper's export repair (Deviation 7); here it gives the same values as scoring the CAD solids.
$/part = one-shot $0.09 + loop ($0.36 boxsil, $0.33 VLM judge). Unit-cube IoU for the VLM judge: evaluator's 47-part value 0.491 x 47/48.

## Table B1 rows (paired, n = 48, tie |Δ| ≤ 0.005, Holm over the two)

| Paired difference | Strict | W/T/L, p (Holm p) | Repair | W/T/L, p (Holm p) |
|---|---|---|---|---|
| v2: Ours final − one-shot (H1 analogue) | +0.014 [−0.027, +0.047] | 25/11/12, 0.027 (0.053) | +0.033 [+0.011, +0.056] | 28/9/11, 0.003 (0.007) |
| v2: Ours − VLM judge (H2 analogue) | +0.034 [−0.021, +0.087] | 29/7/12, 0.027 (0.053) | +0.037 [+0.008, +0.067] | 30/6/12, 0.007 (0.007) |
| v2: VLM judge − one-shot | −0.019 [−0.082, +0.044] | 15/14/19, 0.654 | −0.004 [−0.043, +0.033] | 16/14/18, 0.959 |

Edit level (each run's own edits, decisive = |ΔIoU| > 0.005, strict): camera-free judge 68% right
(213 edits), keeps 21% of harmful, rejects 49% of helpful; VLM judge 54% (165), 44%, 49%. Different edit pools,
so not a Table 3 row; the same-edit replay is results/boxsil/oldjudge.md (boxsil 76% vs old gate 56%, threshold 0.02).

## Paste-ready text

**Sec. 3.6 (new), A camera-free judge.** The gate of Sec. 3.3 renders every candidate through the estimated
cameras, so a wrong camera makes it reward a distorted shape (Sec. 5.4). After the pre-registered study we tried
a decision that does not trust the extrinsics. For each view the candidate is posed freely (rotation,
translation, zoom) to match that view's SAM 3 mask, with one program axis within 10° of the vertical, so the
part rests on a face. The outline score is the mean silhouette IoU at these poses. A second score compares
proportions: each view's masked depth is lifted with its own intrinsics only, a box is fitted to it, and the
median sorted proportions over the views are compared with those of the candidate's bounding box. An edit is
kept if Δbox + 2 Δoutline > 0. There is no mask fit, so round 0 is the one-shot program.

**Sec. 5.4, new paragraph after the Table 5 paragraph.** We also re-ran the image-only setting with new SAM 3
masks, a new VGGT run and cameras picked for consistency, and with the camera-free judge of Sec. 3.6. Like the
follow-up of Table 5, this was designed after the pre-registered results were known (Deviation 9). Gemini wrote
a new one-shot program for each part (0.638 aligned IoU), and both loops start from it. The camera-free judge
raises it to 0.652 (+0.014 [−0.027, +0.047], W/T/L 25/11/12, p = 0.027) and ends above the VLM judge
(0.618; +0.034, p = 0.027). With the export repair the gains are +0.033 (p = 0.003) and +0.037 (p = 0.007).
Of the decisive edits, the camera-free judge decided 68% correctly and kept 21% of the harmful ones; the VLM judge
decided 54% correctly and kept 44%. The oracle loop is still ahead (0.697 strict), but the gap shrinks from
0.152 to 0.045. The new one-shot is itself better than the pre-registered one (0.638 vs 0.592), so these rows
should be compared with each other and not with the pre-registered image-only rows.

**Appendix B, Deviation 9.** After the final scoring we built new image-only targets (SAM 3 masks, VGGT,
cameras chosen by a pose-consistency test, no ground truth) and a camera-free keep decision (Sec. 3.6). Gemini
wrote a new one-shot program per part. For 00020942 it did not produce a program that builds, and we count that
part as 0 (IR 2.1%). These runs are exploratory and are reported apart from the pre-registered tests.

**Abstract, replace "With poses estimated by VGGT the gain is not significant, because ..."**: With poses
estimated by VGGT the pre-registered gain is not significant, because on most parts at least one estimated camera
is more than 30° off; a later camera-free keep decision raises aligned IoU over its own one-shot by 0.014
(0.033 with the export repair) and beats a VLM judge from the same start.

**Discussion, "The largest remaining gap" paragraph**: update "0.596 aligned IoU" to mention the camera-free
judge (0.652 strict / 0.702 repair vs oracle 0.697 / 0.781).

**Sec. 5.4, first paragraph**: "every method produced valid CAD for every part" stays true for the
pre-registered rows only; the v2 rows have IR 2.1% (00020942).
