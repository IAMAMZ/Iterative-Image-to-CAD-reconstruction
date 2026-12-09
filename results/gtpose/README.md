# Old vs new judge, with GT cameras and GT-free cameras (2026-12-09)

> Rescored 2026-12-09: these aln numbers use mesh booleans, which gave 0 to valid solids with non-watertight meshes. `results/cad_iou/README.md` has the same tables with those programs scored on their CAD solids (all 49 parts).

49 RealCAD test parts (`results/vlmjudge/parts49.txt`), Gemini 3.8 Flash, 6 edit rounds, launched by `launch.sh`.

| setting | targets | one-shot | judge |
|---|---|---|---|
| GT poses, old | `realcad_test50_gt_vggtdepth_v2_hullscaled` (GT-fit cameras, v2 masks, hull-scaled VGGT depth) | new, `init49/` | geo gate (outline + depth at the given cameras) |
| GT poses, new | same | same `init49/` | boxsil at the given cameras (`--judge boxsil` without `--camfree`) |
| GT-free, old | `realcad_test50_v2_pc` (consistency-picked cameras) | `results/boxsil/init49` | geo gate |
| GT-free, new | same | same | boxsil, camfree (`results/dbjudge/README_boxsil.md`) |

Score: aln (3D IoU after a similarity alignment to the GT; 0 if the mesh is not watertight). Per-run tables:
`README_gtpose_old.md`, `README_gtpose_new.md`, `README_gtfree_old.md` (`results/dbjudge/evaluate.py`). The
"Skipped" line in `README_gtfree_old.md` is wrong: it lists parts the stopped processes (part1-4) never reached; the
resumed processes (part5-8) ran all of them, and all 49 are in the table.

## Results, 43 parts watertight in all 8 programs (one-shots and finals)

Left out: 00014960, 00015961, 00016271, 00045236, 00081261, 00082178.

| setting | one-shot | loop final | Δ | W/T/L vs one-shot | calls right (decisive edits) |
|---|---|---|---|---|---|
| GT poses, old | 0.679 | 0.684 | +0.005 ± 0.020 | 19/10/14 | 56% (87/156) |
| GT poses, new | 0.679 | **0.713** | **+0.034 ± 0.019** | 22/10/11 | 66% (112/169) |
| GT-free, old | 0.683 | 0.689 | +0.006 ± 0.026 | 16/8/19 | 58% (88/153) |
| GT-free, new | 0.683 | **0.718** | **+0.035 ± 0.013** | 18/18/7 | 77% (112/145) |

Paired finals: new − old = +0.029 ± 0.016 (GT poses) and +0.029 ± 0.020 (GT-free). GT − GT-free cameras = −0.005 for
both judges (± 0.025-0.029). Calls: all edits of each run, all 49 parts.

- The new judge beats the old one by the same +0.03 with either set of cameras.
- The GT cameras do not help either judge: the GT-free cameras give the same finals.
- The old judge's gain in registered IoU with GT cameras (0.238 -> 0.342 in the logs) is placement, not shape: aln
  barely moves (+0.005).

Gemini cost: one-shot $4.42, GT poses old $23.03, GT poses new $22.43, GT-free old $23.86 (incl. the stopped run).
