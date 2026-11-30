# RealCAD test50: how good are the estimated measurements?

50 parts. Camera error = worst view's angle between the VGGT camera and the GT-fit camera of the same photo (analysis only: uses the GT). Flag and hull need no GT.

- VGGT self-check flags: {'ok': 27, 'inconsistent_views': 18, 'symmetric_or_single_view': 5}
- worst-view camera error: median 100 deg; > 30 deg on 34 of 50 parts
- visual hull, image-only (VGGT cameras): {'empty': 14, 'ok': 35, 'too few views': 1}
- visual hull, GT-fit cameras: {'ok': 49, 'too few views': 1}
- views per part: {4: 48, 2: 1, 1: 1}
- GT watertight: 50 of 50
- GT-fit flags: {'ok': 47, 'check': 3}

| VGGT flag | parts | median worst-view camera error (deg) | empty hull (img) |
|---|---|---|---|
| inconsistent_views | 18 | 121 | 12 |
| ok | 27 | 10 | 2 |
| symmetric_or_single_view | 5 | 156 | 0 |

## Camera classes (pairs of views; see the script's docstring)

- {'wrong': 19, 'good': 15, 'aliased': 15, '1 view': 1}
- raw pair errors fall in two groups: [2, 4, 5, 5, 5, 5, 6, 6, 8, 10, 15, 16, 17, 18, 28, 58, 65, 124, 132, 141, 152, 158, 160, 162, 173, 174, 176, 177, 177, 177, 178, 178, 178, 178, 179, 179, 179, 179, 179, 179, 179, 180, 180, 180, 180, 180, 180, 180, 180]
- smallest separation of two GT-fit cameras, over all parts: 67 deg

| class | parts | VGGT cameras within 25 deg of each other | median smallest separation (deg) |
|---|---|---|---|
| good | 15 | 0 | 80 |
| aliased | 15 | 13 | 3 |
| wrong | 19 | 13 | 12 |
| 1 view | 1 | 0 | nan |

## GT-free certificates (which parts' measurements to trust)

| certificate | parts | good | aliased | wrong | 1 view |
|---|---|---|---|---|---|
| v1 (pre-registered): VGGT flag ok and a non-empty hull | 25 | 15 | 7 | 3 | 0 |
| v2: v1 and every two cameras ≥ 25 deg apart | 16 | 15 | 1 | 0 | 0 |

v2's threshold: parts kept for a separation threshold of {6: 16, 15: 16, 25: 16, 31: 16, 32: 15, 45: 15, 58: 15} deg (the same set anywhere from 6 to 31 deg).
