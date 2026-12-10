# VGGT re-run on the current SAM masks (2026-12-02)

The original VGGT run (2026-11-19) used the first SAM pass, which found nothing in views 1/3/4 of 00103629 and 1/3 of
00101787; those photos were left out of VGGT's input. The masks were redone on 2026-11-26 (fallback prompts, holes
kept), and VGGT's old depth was only re-masked. This re-run feeds VGGT all 200 photos cut out by the current masks.

- inputs: `data/prep_realcad_recon_inputs.py --split test50 --out out/realcad_recon_in_v2.zip` (crops:
  `data/realcad/test50_v2/vggt_crops.json`); `data/notebooks/recon_realcad.ipynb` on Kaggle (T4, VGGT-1B, 136 s for 50 parts)
- output: `out/realcad_recon_out.zip` -> `data/convert_realcad_vggt.py --zip out/realcad_recon_out.zip --split
  test50_v2 --crops out/realcad_recon_in_v2.crops.json` -> split `data/realcad/test50_v2` (test50 left untouched)
- camera classes vs GT-fit (`compare_cams.py` -> `compare_cams.md`): old 15 good / 15 aliased / 19 wrong / 1 single
  view; new 15 / 16 / 19 / 0. 00103629 now has 4 views but they are wrong (169 deg); 00091649 wrong -> aliased;
  00101787 stays good with 4 views. Otherwise the same classes.

## Consistency search and mask IoU on the new cameras (`results/pose_consistency_v2`)

`data/pose_consistency.py --split test50_v2`, `data/pose_mask_iou.py --split test50_v2 --scores results/pose_consistency_v2/scores.csv`.

| cameras | good | aliased | wrong | mask IoU (GT mesh placed, SAM masks) |
|---|---|---|---|---|
| new VGGT as is | 15 | 16 | 19 | 0.671 |
| new VGGT refined (no flips) | – | – | – | 0.790 |
| new VGGT -> GT-free pick | 12 | 20 | 18 | 0.868 |
| GT-fit | – | – | – | 0.949 |

Old run for comparison (`results/pose_consistency`): 15/15/19 -> 13/19/17; mask IoU 0.671 -> 0.863.

## Hand-over (`handover_all.py`, refine.py's rule, no Gemini)

Split `test50_v2_pc` (picked cameras for all 50, `data/consistency_pose_split.py --src data/realcad/test50_v2`).

| cameras | to the judge, tol 0.06, 48 eval parts | wrong parts kept on the gate | to the judge, tol 0.03, 50 parts |
|---|---|---|---|
| VGGT old (reproduces the team's 30/48) | 30/48 | 2 | 40/50 |
| VGGT new | 30/48 | 2 | 40/50 |
| picked (new) | 3/48 | 15 | 15/50 |
| GT-fit + GT depth | 1/48 | 0 | 1/50 |

Refinement makes wrong cameras self-consistent, so the view-weight check stops seeing them: with the picked
cameras the current hand-over rule lets most wrong-camera parts through. It needs another signal there.
