# Past RealCAD results, rescored on the CAD solids (2026-12-09)

aln was 3D IoU after a similarity alignment, by mesh booleans: 0 whenever the exported mesh was not watertight, even for a valid solid. Now the IoU is taken on the CAD solids (`data/cad_iou.py`): same alignment, OpenCASCADE booleans on the program's `solid.step` and the GT's STEP. All 49 parts count.

- Rescored: 108 programs that scored 0 (out of 2062 programs in the score tables). Still 0: 0.
- Check on 41 random programs that already scored > 0: CAD − mesh IoU = +0.0000 on average, at most 0.0010 in size: the two agree, so only the zeros change.

### GT-free cameras (`realcad_test50_v2_pc`), same one-shot

Was `results/boxsil/compare.md` (45 parts), `results/vlmjudge/README.md` (45 comparable) and `results/gtpose/README.md` (43).

49 parts.

| | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot | calls right (edits that change aln by > 0.02) |
|---|---|---|---|---|
| one-shot | 0.679 | | | |
| depth box loop | 0.716 | +0.037 ± 0.020 | 24/10/15 | 59% (103/175) |
| boxsil (box + 2 × outline) | 0.716 | +0.037 ± 0.012 | 21/21/7 | 76% (113/149) |
| VLM judge | 0.673 | -0.006 ± 0.019 | 14/20/15 | 57% (64/112) |
| old judge (outline + depth) | 0.692 | +0.013 ± 0.023 | 21/9/19 | 59% (94/158) |

Per part, new judge (boxsil) − the others: depth box loop +0.000 ± 0.016; VLM judge +0.043 ± 0.016; old judge (outline + depth) +0.024 ± 0.018.

### GT cameras (`realcad_test50_gt_vggtdepth_v2_hullscaled`), same one-shot

Was `results/gtpose/README.md` (43 parts).

49 parts.

| | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot | calls right (edits that change aln by > 0.02) |
|---|---|---|---|---|
| one-shot | 0.663 | | | |
| old judge (outline + depth) | 0.682 | +0.019 ± 0.020 | 23/10/16 | 57% (98/171) |
| new judge (boxsil at the given cameras) | 0.711 | +0.049 ± 0.020 | 26/11/12 | 66% (117/177) |

New − old, per part: +0.030 ± 0.014, W/T/L 25/10/14.

### Four settings side by side

49 parts.

| | old judge | new judge | new − old |
|---|---|---|---|
| GT-free cameras | 0.692 | 0.716 | +0.024 ± 0.018 |
| GT cameras | 0.682 | 0.711 | +0.030 ± 0.014 |

One-shots: GT-free cameras 0.679, GT cameras 0.663 (GT − GT-free -0.017 ± 0.026).

### Same edits, two judges (was `results/boxsil/oldjudge.md`)

The boxsil loop's edits, judged by boxsil (logged) and by the old judge (replayed): 149 edits that change aln by > 0.02; boxsil right 75.8%, old judge right 56.4%.

