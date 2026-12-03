# Offline check of the --camfree judge as built

Offline check of the --camfree judge as built (camfree.py: Z-up poses above the table, MIN_GAIN, the current program re-fitted from the new one's poses) on the same per-round decisions as results/camfit_rescore/decisions.md (no Gemini; truth = aln from results/camfit_rescore).

| cameras | judge | right calls | better edits kept | worse edits rejected |
|---|---|---|---|---|
| VGGT cameras | old judge (gate) | **39%** (14/36) | 7/22 | 7/14 |
| VGGT cameras | free, as tested offline | **56%** (20/36) | 11/22 | 9/14 |
| VGGT cameras | free, as built (camfree.py) | **42%** (15/36) | 2/22 | 13/14 |
| picked cameras | old judge (gate) | **52%** (17/33) | 5/19 | 12/14 |
| picked cameras | free, as tested offline | **73%** (24/33) | 14/19 | 10/14 |
| picked cameras | free, as built (camfree.py) | **58%** (19/33) | 8/19 | 11/14 |
| GT-fit cameras | old judge (gate) | **86%** (19/22) | 11/13 | 8/9 |
| GT-fit cameras | free, as tested offline | **77%** (17/22) | 10/13 | 7/9 |
| GT-fit cameras | free, as built (camfree.py) | **77%** (17/22) | 8/13 | 9/9 |
