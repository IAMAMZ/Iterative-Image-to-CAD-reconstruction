# Handover check (refine.py --handover judge rule, no Gemini)

Per-view weights (view_weights.py); a part goes to the VLM judge when no view reaches 0.5.

| part | VGGT cameras (realcad_test50) | picked cameras (realcad_test50_pc) | GT-fit cameras + GT depth (realcad_test50_gt) |
|---|---|---|---|
| 00015400 | **judge** 0.00 0.00 0.00 0.00 | **judge** 0.42 0.40 0.40 0.42 | geo 1.00 1.00 1.00 1.00 |
| 00016307 | **judge** 0.00 0.00 0.14 0.00 | geo 0.84 0.84 0.60 0.78 | geo 1.00 1.00 1.00 1.00 |
| 00017284 | geo 0.97 0.93 0.71 0.84 | geo 1.00 1.00 1.00 1.00 | geo 1.00 1.00 1.00 1.00 |
| 00020942 | **judge** 0.00 0.00 0.00 0.00 | **judge** 0.00 0.44 0.27 0.27 | geo 1.00 1.00 1.00 1.00 |
| 00050635 | **judge** 0.00 0.00 0.00 0.00 | **judge** 0.23 0.28 0.28 0.28 | geo 1.00 1.00 1.00 1.00 |
| 00051954 | **judge** 0.00 0.00 0.00 0.00 | geo 0.66 0.84 0.86 0.84 | geo 1.00 1.00 1.00 1.00 |
| 00094071 | **judge** 0.00 0.00 0.00 0.00 | **judge** 0.43 0.45 0.43 0.45 | geo 1.00 1.00 1.00 1.00 |
| 00103629 | **judge** 0.00 | **judge** 0.00 | **judge** 0.00 |
| **to the judge** | 7/8 | 5/8 | 1/8 |
