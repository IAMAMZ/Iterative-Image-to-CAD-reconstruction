# Handover check over test50 (refine.py --handover judge rule, no Gemini)

A part goes to the VLM judge when no view weight (view_weights.py) reaches 0.5. Classes use the GT (analysis only).

| cameras | to the judge | of which good | aliased | wrong | 1 view | kept on the measured gate: good | aliased | wrong |
|---|---|---|---|---|---|---|---|---|
| VGGT, old run | 40/50 | 7 | 14 | 18 | 1 | 8 | 1 | 1 |
| VGGT, new run | 40/50 | 7 | 15 | 18 | 0 | 8 | 1 | 1 |
| picked (new run) | 15/50 | 2 | 5 | 8 | 0 | 10 | 15 | 10 |
| GT-fit + GT depth | 1/50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| part | VGGT, old run | VGGT, new run | picked (new run) | GT-fit + GT depth |
|---|---|---|---|---|
| 00000797 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00007186 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00010361 | **judge** (good) | **judge** (good) | geo (good) | geo (gt) |
| 00010397 | **judge** (good) | **judge** (good) | geo (good) | geo (gt) |
| 00011050 | geo (good) | geo (good) | geo (aliased) | geo (gt) |
| 00011412 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00011553 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00011604 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00014960 | geo (wrong) | geo (wrong) | geo (wrong) | geo (gt) |
| 00015400 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00015588 | **judge** (wrong) | **judge** (wrong) | geo (aliased) | geo (gt) |
| 00015690 | **judge** (good) | **judge** (good) | **judge** (good) | geo (gt) |
| 00015793 | **judge** (aliased) | **judge** (aliased) | **judge** (aliased) | geo (gt) |
| 00015961 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00015962 | **judge** (wrong) | **judge** (wrong) | geo (good) | geo (gt) |
| 00016271 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00016307 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00016424 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00017091 | **judge** (good) | **judge** (good) | geo (wrong) | geo (gt) |
| 00017140 | **judge** (good) | **judge** (good) | **judge** (good) | geo (gt) |
| 00017160 | **judge** (good) | **judge** (good) | geo (aliased) | geo (gt) |
| 00017284 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00017308 | geo (aliased) | geo (aliased) | geo (aliased) | geo (gt) |
| 00017363 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00017454 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00017462 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00017637 | geo (good) | geo (good) | geo (good) | geo (gt) |
| 00020942 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00026341 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00037960 | **judge** (aliased) | **judge** (aliased) | **judge** (aliased) | geo (gt) |
| 00045236 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00047996 | **judge** (good) | **judge** (good) | geo (good) | geo (gt) |
| 00050635 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00051954 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00052829 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00068811 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00078629 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00081261 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00082178 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00084665 | **judge** (aliased) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00088279 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
| 00091649 | **judge** (wrong) | **judge** (aliased) | geo (aliased) | geo (gt) |
| 00092611 | **judge** (aliased) | **judge** (aliased) | **judge** (aliased) | geo (gt) |
| 00092773 | **judge** (aliased) | **judge** (aliased) | **judge** (aliased) | geo (gt) |
| 00094071 | **judge** (aliased) | **judge** (aliased) | **judge** (aliased) | geo (gt) |
| 00101787 | geo (good) | geo (good) | geo (aliased) | geo (gt) |
| 00103629 | **judge** (1 view) | **judge** (wrong) | geo (wrong) | **judge** (gt) |
| 00106978 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00113091 | **judge** (wrong) | **judge** (wrong) | geo (wrong) | geo (gt) |
| 00115555 | **judge** (wrong) | **judge** (wrong) | **judge** (wrong) | geo (gt) |
