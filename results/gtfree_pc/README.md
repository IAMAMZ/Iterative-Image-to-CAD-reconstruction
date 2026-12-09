# GT-free paired test: VGGT cameras vs consistency-picked cameras (2026-12-02, 8 parts)

Fully image-only: SAM 3 masks, VGGT depth, cameras from VGGT (arm `gtfree_vggt`) or re-picked and refined by
cross-view mask + depth consistency (`data/pose_consistency.py`, split `data/realcad/test50_pc` built by
`data/consistency_pose_split.py`; arm `gtfree_pc`). No GT anywhere in the inputs; GT only for scoring.

Parts: `parts8.txt` (same 8 as `results/realcad_gtposes`). Both arms start from the same Gemini round-0 programs
(`init_r0/`, written once on the VGGT targets, `--rounds 0`), same flags (`launch.sh`): `--arm geo --mask-fit
--bbox-from masks --depth-align scale_shift --no-weights --residual-view signed --rounds 6`, Gemini 3.8 Flash.
Scores: `eval/` (`realcad_eval.py`), `aln` = 3D IoU after a similarity alignment (primary).

VGGT here is the ORIGINAL run (2026-11-19 masks); 00103629 had one view in it (see `results/vggt_v2`).

| part | pick's camera class | init (Gemini one-shot) | VGGT final | picked final | Δ | earlier rc_img/geo | rc_img/premise | GT cameras, VGGT depth (run C) |
|---|---|---|---|---|---|---|---|---|
| 00015400 | wrong | 0.307 | 0.070 | 0.446 | +0.376 | 0.092 | 0.460 | 0.882 |
| 00016307 | aliased | 0.696 | 0.723 | 0.676 | -0.047 | 0.680 | 0.658 | 0.898 |
| 00017284 | good | 0.589 | 0.611 | 0.658 | +0.047 | 0.649 | 0.535 | 0.861 |
| 00020942 | wrong | 0.167 | 0.092 | 0.167 | +0.075 | 0.182 | 0.141 | 0.525 |
| 00050635 | wrong | 0.611 | 0.433 | 0.282 | -0.151 | 0.153 | 0.296 | 0.913 |
| 00051954 | aliased | 0.836 | 0.825 | 0.861 | +0.036 | 0.726 | 0.889 | 0.977 |
| 00094071 | aliased | 0.825 | 0.833 | 0.790 | -0.042 | 0.858 | 0.899 | 0.890 |
| 00103629 | 1 view (no pick) | 0.640 | 0.655 | 0.644 | -0.011 | 0.669 | 0.527 | (0.935) |
| **mean, 8** | | **0.584** | **0.530** | **0.566** | +0.036 | 0.501 | 0.551 | – |

The init column: the round-0 program before any camera-dependent fit (same in both arms to 0.001).

- Picked vs VGGT, same starts: +0.036 mean, W/T/L 4/0/4; one part (00015400, +0.376) carries the mean. Not
  evidence either way at n = 8, one run each.
- Both arms are above the earlier image-only rc_img/geo (0.501) and the picked arm above rc_img/premise (0.551), but those used other round-0 programs
  and older flags, so that comparison is not paired.
- **Gemini's one-shot program (init, 0.584) beats both loops' final (0.530 / 0.566)** — as in rc_img (init 0.592 >
  final 0.545 over 48 parts). With image-only cameras the measured loop still loses ground on average, most on the parts
  whose cameras stay wrong (00050635: 0.611 -> 0.433 / 0.282); the picked cameras gain over init on 00015400
  (0.307 -> 0.446), where VGGT's lose (0.070).
- The GT-camera run C (0.850 on 7 parts) shows how much is still lost to the cameras.
- Cost: $3.69 (VGGT arm) and $3.83 (picked arm) for 8 parts.
- Handover check (`handover.md`, no Gemini): with the picked cameras 5/8 parts would go to the VLM judge, exactly
  the 3 wrong-camera parts plus 00094071 (weights 0.43-0.45) and the single-view 00103629; with VGGT's 7/8.
