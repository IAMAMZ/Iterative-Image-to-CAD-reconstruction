# VGGT re-run on the current SAM masks (test50_v2) vs the original run (test50)

Classes vs the GT-fit cameras modulo the part's symmetries (good <= 30 deg pair error; aliased = good once a view may be turned by a symmetry; wrong otherwise). err = worst pair error modulo symmetries, deg.

| run | good | aliased | wrong | 1 view |
|---|---|---|---|---|
| old (2026-11-19 masks) | 15 | 15 | 19 | 1 |
| new (current masks) | 15 | 16 | 19 | 0 |

Transitions (old -> new): 1 view -> wrong: 1, wrong -> aliased: 1

| part | old views | old class | old err | new views | new class | new err | new flag |
|---|---|---|---|---|---|---|---|
| 00000797 | 4 | wrong | 65.1 | 4 | wrong | 65.1 | ok |
| 00007186 | 4 | good | 4.9 | 4 | good | 4.9 | ok |
| 00010361 | 4 | good | 17.8 | 4 | good | 17.8 | ok |
| 00010397 | 4 | good | 7.8 | 4 | good | 7.8 | ok |
| 00011050 | 4 | good | 17.0 | 4 | good | 17.0 | ok |
| 00011412 | 4 | aliased | 8.3 | 4 | aliased | 8.3 | inconsistent_views |
| 00011553 | 4 | aliased | 5.7 | 4 | aliased | 5.7 | symmetric_or_single_view |
| 00011604 | 4 | wrong | 179.1 | 4 | wrong | 179.1 | inconsistent_views |
| 00014960 | 4 | wrong | 176.9 | 4 | wrong | 176.9 | inconsistent_views |
| 00015400 | 4 | wrong | 83.7 | 4 | wrong | 83.7 | inconsistent_views |
| 00015588 | 4 | wrong | 40.8 | 4 | wrong | 40.8 | inconsistent_views |
| 00015690 | 4 | good | 15.9 | 4 | good | 15.9 | ok |
| 00015793 | 4 | aliased | 3.2 | 4 | aliased | 5.5 | symmetric_or_single_view |
| 00015961 | 4 | aliased | 29.4 | 4 | aliased | 29.4 | inconsistent_views |
| 00015962 | 4 | wrong | 141.2 | 4 | wrong | 172.9 | inconsistent_views |
| 00016271 | 4 | wrong | 157.9 | 4 | wrong | 157.9 | inconsistent_views |
| 00016307 | 4 | aliased | 1.8 | 4 | aliased | 1.8 | ok |
| 00016424 | 4 | good | 5.9 | 4 | good | 5.9 | ok |
| 00017091 | 4 | good | 28.1 | 4 | good | 26.6 | ok |
| 00017140 | 4 | good | 9.9 | 4 | good | 9.9 | ok |
| 00017160 | 4 | good | 6.3 | 4 | good | 6.3 | ok |
| 00017284 | 4 | good | 4.6 | 4 | good | 4.6 | ok |
| 00017308 | 4 | aliased | 6.2 | 4 | aliased | 6.2 | ok |
| 00017363 | 4 | good | 5.0 | 4 | good | 5.0 | ok |
| 00017454 | 4 | aliased | 5.7 | 4 | aliased | 5.7 | ok |
| 00017462 | 4 | good | 3.9 | 4 | good | 3.9 | ok |
| 00017637 | 4 | good | 2.5 | 4 | good | 2.5 | ok |
| 00020942 | 4 | wrong | 87.1 | 4 | wrong | 86.4 | inconsistent_views |
| 00026341 | 4 | wrong | 176.1 | 4 | wrong | 176.1 | ok |
| 00037960 | 4 | aliased | 3.2 | 4 | aliased | 3.2 | symmetric_or_single_view |
| 00045236 | 4 | wrong | 58.0 | 4 | wrong | 58.0 | inconsistent_views |
| 00047996 | 4 | good | 5.0 | 4 | good | 5.0 | ok |
| 00050635 | 4 | wrong | 55.9 | 4 | wrong | 55.9 | inconsistent_views |
| 00051954 | 4 | aliased | 5.8 | 4 | aliased | 5.8 | inconsistent_views |
| 00052829 | 4 | wrong | 178.8 | 4 | wrong | 178.8 | ok |
| 00068811 | 4 | aliased | 6.7 | 4 | aliased | 6.7 | ok |
| 00078629 | 4 | aliased | 7.4 | 4 | aliased | 7.4 | symmetric_or_single_view |
| 00081261 | 4 | wrong | 46.2 | 4 | wrong | 46.2 | inconsistent_views |
| 00082178 | 4 | wrong | 178.4 | 4 | wrong | 178.4 | inconsistent_views |
| 00084665 | 4 | aliased | 5.2 | 4 | aliased | 5.2 | ok |
| 00088279 | 4 | wrong | 179.5 | 4 | wrong | 179.5 | ok |
| 00091649 | 4 | wrong | 35.6 | 4 | aliased | 19.1 | ok |
| 00092611 | 4 | aliased | 21.4 | 4 | aliased | 21.4 | inconsistent_views |
| 00092773 | 4 | aliased | 12.5 | 4 | aliased | 12.5 | ok |
| 00094071 | 4 | aliased | 28.2 | 4 | aliased | 28.2 | ok |
| 00101787 | 2 | good | 8.4 | 4 | good | 22.1 | ok |
| 00103629 | 1 | 1 view | None | 4 | wrong | 169.5 | inconsistent_views |
| 00106978 | 4 | wrong | 175.9 | 4 | wrong | 175.9 | inconsistent_views |
| 00113091 | 4 | wrong | 123.6 | 4 | wrong | 123.6 | inconsistent_views |
| 00115555 | 4 | wrong | 132.4 | 4 | wrong | 171.4 | inconsistent_views |
