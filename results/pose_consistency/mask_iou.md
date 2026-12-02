# Mask IoU of the GT mesh placed under each camera set (SAM masks; GT mesh used, analysis only)

49 parts; mean over views per part, then over parts.

| cameras | mean IoU | median | parts >= 0.9 | parts < 0.7 |
|---|---|---|---|---|
| GT-fit | 0.949 | 0.958 | 46 | 0 |
| VGGT as is | 0.671 | 0.699 | 9 | 25 |
| VGGT refined (no flips) | 0.783 | 0.881 | 20 | 15 |
| GT-free pick (flips + refined) | 0.863 | 0.890 | 23 | 2 |

By VGGT / pick class:

| class | VGGT parts | VGGT IoU | picked parts | picked IoU |
|---|---|---|---|---|
| good | 15 | 0.863 | 13 | 0.925 |
| aliased | 15 | 0.733 | 19 | 0.899 |
| wrong | 19 | 0.469 | 17 | 0.777 |
