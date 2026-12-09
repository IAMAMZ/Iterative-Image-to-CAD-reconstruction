# Mask IoU of the GT mesh placed under each camera set (SAM masks; GT mesh used, analysis only)

50 parts; mean over views per part, then over parts.

| cameras | mean IoU | median | parts >= 0.9 | parts < 0.7 |
|---|---|---|---|---|
| GT-fit | 0.949 | 0.958 | 47 | 0 |
| VGGT as is | 0.671 | 0.699 | 8 | 26 |
| VGGT refined (no flips) | 0.790 | 0.880 | 20 | 14 |
| GT-free pick (flips + refined) | 0.868 | 0.899 | 25 | 2 |

By VGGT / pick class:

| class | VGGT parts | VGGT IoU | picked parts | picked IoU |
|---|---|---|---|---|
| good | 15 | 0.861 | 12 | 0.924 |
| aliased | 16 | 0.718 | 20 | 0.901 |
| wrong | 19 | 0.481 | 18 | 0.793 |
