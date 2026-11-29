# RealCAD test50: how good are the estimated measurements?

50 parts. Camera error = worst view's angle between the VGGT camera and the GT-fit camera of the same photo (analysis only: uses the GT). Flag and hull need no GT.

- VGGT self-check flags: {'ok': 27, 'inconsistent_views': 18, 'symmetric_or_single_view': 5}
- worst-view camera error: median 100 deg; > 30 deg on 34 of 50 parts
- visual hull, image-only (VGGT cameras): {'empty': 14, 'ok': 35, 'too few views': 1}
- visual hull, GT-fit cameras: {'ok': 50}
- views per part: {4: 48, 2: 1, 1: 1}
- GT watertight: 50 of 50
- GT-fit flags: {'ok': 47, 'check': 3}

| VGGT flag | parts | median worst-view camera error (deg) | empty hull (img) |
|---|---|---|---|
| inconsistent_views | 18 | 121 | 12 |
| ok | 27 | 10 | 2 |
| symmetric_or_single_view | 5 | 156 | 0 |
