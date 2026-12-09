# Per-round decisions: does the judge keep the edits that truly help?

Per-round keep/reject accuracy: at each round the VLM proposes an edit; a judge keeps it or not. Right call = keep when the edit is truly better (3D IoU after alignment, `aln`) than the current program, reject when it is truly worse. Edits within 0.02 of the current program count as ties (either call is fine), reported apart.

| cameras | judge | right calls | truly better edits kept | truly worse edits rejected | ties |
|---|---|---|---|---|---|
| VGGT cameras | old judge (the loop's gate) | **39%** (14/36) | 7/22 | 7/14 | 10 |
| VGGT cameras | new judge: free, cold | **56%** (20/36) | 11/22 | 9/14 | 10 |
| VGGT cameras | new judge: free, warm | **56%** (20/36) | 11/22 | 9/14 | 10 |
| VGGT cameras | silhouette through the cameras | **39%** (14/36) | 7/22 | 7/14 | 10 |
| picked cameras | old judge (the loop's gate) | **52%** (17/33) | 5/19 | 12/14 | 13 |
| picked cameras | new judge: free, cold | **73%** (24/33) | 14/19 | 10/14 | 13 |
| picked cameras | new judge: free, warm | **76%** (25/33) | 15/19 | 10/14 | 13 |
| picked cameras | silhouette through the cameras | **58%** (19/33) | 7/19 | 12/14 | 13 |
| GT-fit cameras | old judge (the loop's gate) | **86%** (19/22) | 11/13 | 8/9 | 17 |
| GT-fit cameras | new judge: free, cold | **77%** (17/22) | 10/13 | 7/9 | 17 |
| GT-fit cameras | silhouette through the cameras | **82%** (18/22) | 9/13 | 9/9 | 17 |

Baselines: always reject = the share of truly worse edits; always keep = the share of truly better ones.

| cameras | part | round | current | edit | true change | truth | old judge | new judge (cold) |
|---|---|---|---|---|---|---|---|---|
| GT-fit cameras | 00015400 | 1 | init_fit | round_01_kept/mask_fit | 0.026 | better | keep | keep |
| GT-fit cameras | 00015400 | 2 | round_01_kept/mask_fit | round_02_kept/mask_fit | 0.053 | better | keep | keep |
| GT-fit cameras | 00015400 | 3 | round_02_kept/mask_fit | round_03_kept/mask_fit | 0.126 | better | keep | keep |
| GT-fit cameras | 00015400 | 4 | round_03_kept/mask_fit | round_04_rejected/mask_fit | -0.05 | worse | reject | reject |
| GT-fit cameras | 00015400 | 5 | round_03_kept/mask_fit | round_05_rejected/mask_fit | -0.035 | worse | reject | reject |
| GT-fit cameras | 00015400 | 6 | round_03_kept/mask_fit | round_06_rejected/mask_fit | -0.004 | tie | reject | reject |
| GT-fit cameras | 00050635 | 1 | init_fit | round_01_rejected | -0.095 | worse | reject | reject |
| GT-fit cameras | 00016307 | 1 | init_fit | round_01_kept | 0.187 | better | keep | reject |
| GT-fit cameras | 00016307 | 2 | round_01_kept | round_02_kept/mask_fit | -0.034 | worse | keep | keep |
| GT-fit cameras | 00016307 | 3 | round_02_kept/mask_fit | round_03_kept/mask_fit | -0.008 | tie | keep | keep |
| GT-fit cameras | 00016307 | 4 | round_03_kept/mask_fit | round_04_rejected | -0.018 | tie | reject | keep |
| GT-fit cameras | 00016307 | 5 | round_03_kept/mask_fit | round_05_rejected | -0.019 | tie | reject | reject |
| GT-fit cameras | 00016307 | 6 | round_03_kept/mask_fit | round_06_rejected | 0.028 | better | reject | reject |
| GT-fit cameras | 00051954 | 1 | init_fit | round_01_kept/mask_fit | 0.201 | better | keep | keep |
| GT-fit cameras | 00051954 | 2 | round_01_kept/mask_fit | round_02_kept/mask_fit | 0.039 | better | keep | keep |
| GT-fit cameras | 00051954 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | -0.028 | worse | reject | reject |
| GT-fit cameras | 00017284 | 1 | init_fit | round_01_kept/mask_fit | 0.018 | tie | keep | keep |
| GT-fit cameras | 00017284 | 2 | round_01_kept/mask_fit | round_02_kept | -0.0 | tie | keep | keep |
| GT-fit cameras | 00017284 | 3 | round_02_kept | round_03_rejected/mask_fit | -0.082 | worse | reject | keep |
| GT-fit cameras | 00017284 | 4 | round_02_kept | round_04_kept/mask_fit | 0.049 | better | keep | keep |
| GT-fit cameras | 00017284 | 5 | round_04_kept/mask_fit | round_05_rejected/mask_fit | -0.028 | worse | reject | reject |
| GT-fit cameras | 00017284 | 6 | round_04_kept/mask_fit | round_06_rejected/mask_fit | -0.072 | worse | reject | reject |
| GT-fit cameras | 00094071 | 1 | init_fit | round_01_kept | 0.033 | better | keep | keep |
| GT-fit cameras | 00094071 | 2 | round_01_kept | round_02_kept | -0.004 | tie | keep | reject |
| GT-fit cameras | 00094071 | 3 | round_02_kept | round_03_rejected | -0.001 | tie | reject | keep |
| GT-fit cameras | 00094071 | 4 | round_02_kept | round_04_rejected/mask_fit | 0.005 | tie | reject | keep |
| GT-fit cameras | 00094071 | 5 | round_02_kept | round_05_rejected | 0.001 | tie | reject | keep |
| GT-fit cameras | 00020942 | 1 | init_fit | round_01_kept | 0.011 | tie | keep | keep |
| GT-fit cameras | 00020942 | 2 | round_01_kept | round_02_kept | 0.045 | better | keep | keep |
| GT-fit cameras | 00020942 | 3 | round_02_kept | round_03_rejected/mask_fit | -0.083 | worse | reject | reject |
| GT-fit cameras | 00020942 | 4 | round_02_kept | round_04_kept/mask_fit | 0.158 | better | keep | reject |
| GT-fit cameras | 00020942 | 5 | round_04_kept/mask_fit | round_05_rejected/mask_fit | 0.047 | better | reject | keep |
| GT-fit cameras | 00020942 | 6 | round_04_kept/mask_fit | round_06_kept | 0.016 | tie | keep | keep |
| GT-fit cameras | 00103629 | 1 | init_fit | round_01_rejected | 0.008 | tie | reject | reject |
| GT-fit cameras | 00103629 | 2 | init_fit | round_02_kept/mask_fit | 0.176 | better | keep | keep |
| GT-fit cameras | 00103629 | 3 | round_02_kept/mask_fit | round_03_rejected | 0.012 | tie | reject | keep |
| GT-fit cameras | 00103629 | 4 | round_02_kept/mask_fit | round_04_rejected | -0.001 | tie | reject | keep |
| GT-fit cameras | 00103629 | 5 | round_02_kept/mask_fit | round_05_rejected/mask_fit | -0.008 | tie | reject | keep |
| GT-fit cameras | 00103629 | 6 | round_02_kept/mask_fit | round_06_rejected | 0.006 | tie | reject | keep |
| picked cameras | 00015400 | 1 | init_fit | round_01_rejected/mask_fit | -0.061 | worse | reject | reject |
| picked cameras | 00015400 | 2 | init_fit | round_02_rejected/mask_fit | -0.049 | worse | reject | reject |
| picked cameras | 00015400 | 3 | init_fit | round_03_rejected/mask_fit | 0.057 | better | reject | reject |
| picked cameras | 00015400 | 4 | init_fit | round_04_rejected | 0.0 | tie | reject | reject |
| picked cameras | 00015400 | 5 | init_fit | round_05_rejected | 0.028 | better | reject | keep |
| picked cameras | 00015400 | 6 | init_fit | round_06_kept/mask_fit | 0.014 | tie | keep | reject |
| picked cameras | 00016307 | 1 | init_fit | round_01_kept/mask_fit | 0.287 | better | keep | reject |
| picked cameras | 00016307 | 2 | round_01_kept/mask_fit | round_02_kept/mask_fit | 0.09 | better | keep | keep |
| picked cameras | 00016307 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | 0.09 | better | reject | keep |
| picked cameras | 00016307 | 4 | round_02_kept/mask_fit | round_04_rejected/mask_fit | 0.05 | better | reject | reject |
| picked cameras | 00016307 | 5 | round_02_kept/mask_fit | round_05_rejected/mask_fit | 0.016 | tie | reject | keep |
| picked cameras | 00016307 | 6 | round_02_kept/mask_fit | round_06_kept/mask_fit | -0.027 | worse | keep | keep |
| picked cameras | 00017284 | 1 | init_fit | round_01_kept/mask_fit | 0.125 | better | keep | keep |
| picked cameras | 00017284 | 2 | round_01_kept/mask_fit | round_02_rejected/mask_fit | -0.07 | worse | reject | reject |
| picked cameras | 00017284 | 3 | round_01_kept/mask_fit | round_03_rejected/mask_fit | -0.03 | worse | reject | keep |
| picked cameras | 00017284 | 4 | round_01_kept/mask_fit | round_04_rejected/mask_fit | -0.018 | tie | reject | reject |
| picked cameras | 00017284 | 5 | round_01_kept/mask_fit | round_05_rejected/mask_fit | -0.106 | worse | reject | reject |
| picked cameras | 00017284 | 6 | round_01_kept/mask_fit | round_06_rejected/mask_fit | 0.042 | better | reject | reject |
| picked cameras | 00020942 | 1 | init | round_01_rejected/mask_fit | -0.036 | worse | reject | keep |
| picked cameras | 00020942 | 2 | init | round_02_rejected/mask_fit | 0.001 | tie | reject | keep |
| picked cameras | 00020942 | 3 | init | round_03_rejected/mask_fit | -0.004 | tie | reject | keep |
| picked cameras | 00020942 | 4 | init | round_04_rejected/mask_fit | -0.003 | tie | reject | keep |
| picked cameras | 00020942 | 5 | init | round_05_rejected/mask_fit | 0.229 | better | reject | keep |
| picked cameras | 00020942 | 6 | init | round_06_rejected/mask_fit | 0.002 | tie | reject | keep |
| picked cameras | 00050635 | 1 | init_fit | round_01_rejected/mask_fit | 0.193 | better | reject | keep |
| picked cameras | 00050635 | 2 | init_fit | round_02_rejected/mask_fit | 0.026 | better | reject | keep |
| picked cameras | 00050635 | 3 | init_fit | round_03_rejected/mask_fit | 0.084 | better | reject | keep |
| picked cameras | 00050635 | 4 | init_fit | round_04_rejected/mask_fit | 0.123 | better | reject | keep |
| picked cameras | 00050635 | 5 | init_fit | round_05_rejected/mask_fit | 0.004 | tie | reject | keep |
| picked cameras | 00050635 | 6 | init_fit | round_06_kept/mask_fit | 0.024 | better | keep | keep |
| picked cameras | 00051954 | 1 | init_fit | round_01_rejected/mask_fit | -0.119 | worse | reject | reject |
| picked cameras | 00051954 | 2 | init_fit | round_02_rejected/mask_fit | -0.028 | worse | reject | reject |
| picked cameras | 00051954 | 3 | init_fit | round_03_rejected/mask_fit | 0.065 | better | reject | keep |
| picked cameras | 00051954 | 4 | init_fit | round_04_rejected/mask_fit | -0.048 | worse | reject | reject |
| picked cameras | 00094071 | 1 | init_fit | round_01_kept/mask_fit | -0.106 | worse | keep | reject |
| picked cameras | 00094071 | 2 | round_01_kept/mask_fit | round_02_kept/mask_fit | 0.012 | tie | keep | keep |
| picked cameras | 00094071 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | 0.092 | better | reject | keep |
| picked cameras | 00094071 | 4 | round_02_kept/mask_fit | round_04_rejected/mask_fit | 0.089 | better | reject | reject |
| picked cameras | 00094071 | 5 | round_02_kept/mask_fit | round_05_rejected/mask_fit | 0.081 | better | reject | keep |
| picked cameras | 00094071 | 6 | round_02_kept/mask_fit | round_06_rejected | 0.0 | tie | reject | reject |
| picked cameras | 00103629 | 1 | init_fit | round_01_rejected/mask_fit | -0.021 | worse | reject | keep |
| picked cameras | 00103629 | 2 | init_fit | round_02_kept | 0.053 | better | keep | keep |
| picked cameras | 00103629 | 3 | round_02_kept | round_03_rejected | -0.001 | tie | reject | keep |
| picked cameras | 00103629 | 4 | round_02_kept | round_04_kept/mask_fit | -0.013 | tie | keep | keep |
| picked cameras | 00103629 | 5 | round_04_kept/mask_fit | round_05_rejected/mask_fit | -0.199 | worse | reject | reject |
| picked cameras | 00103629 | 6 | round_04_kept/mask_fit | round_06_rejected/mask_fit | -0.031 | worse | reject | reject |
| VGGT cameras | 00015400 | 1 | init | round_01_kept/mask_fit | -0.177 | worse | keep | reject |
| VGGT cameras | 00015400 | 2 | round_01_kept/mask_fit | round_02_rejected/mask_fit | 0.231 | better | reject | keep |
| VGGT cameras | 00015400 | 3 | round_01_kept/mask_fit | round_03_kept/mask_fit | -0.074 | worse | keep | reject |
| VGGT cameras | 00015400 | 4 | round_03_kept/mask_fit | round_04_rejected/mask_fit | 0.239 | better | reject | reject |
| VGGT cameras | 00015400 | 5 | round_03_kept/mask_fit | round_05_kept/mask_fit | 0.013 | tie | keep | reject |
| VGGT cameras | 00015400 | 6 | round_05_kept/mask_fit | round_06_rejected/mask_fit | 0.357 | better | reject | reject |
| VGGT cameras | 00016307 | 1 | init_fit | round_01_kept/mask_fit | 0.152 | better | keep | keep |
| VGGT cameras | 00016307 | 2 | round_01_kept/mask_fit | round_02_rejected/mask_fit | -0.222 | worse | reject | reject |
| VGGT cameras | 00016307 | 3 | round_01_kept/mask_fit | round_03_kept | 0.116 | better | keep | reject |
| VGGT cameras | 00016307 | 4 | round_03_kept | round_04_kept | -0.033 | worse | keep | reject |
| VGGT cameras | 00017284 | 1 | init_fit | round_01_rejected/mask_fit | 0.099 | better | reject | keep |
| VGGT cameras | 00017284 | 2 | init_fit | round_02_kept/mask_fit | 0.086 | better | keep | keep |
| VGGT cameras | 00017284 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | 0.002 | tie | reject | keep |
| VGGT cameras | 00017284 | 4 | round_02_kept/mask_fit | round_04_rejected/mask_fit | 0.02 | better | reject | reject |
| VGGT cameras | 00017284 | 5 | round_02_kept/mask_fit | round_05_rejected | -0.009 | tie | reject | reject |
| VGGT cameras | 00017284 | 6 | round_02_kept/mask_fit | round_06_rejected/mask_fit | -0.074 | worse | reject | reject |
| VGGT cameras | 00020942 | 1 | init_fit | round_01_rejected/mask_fit | 0.104 | better | reject | reject |
| VGGT cameras | 00020942 | 2 | init_fit | round_02_kept/mask_fit | 0.009 | tie | keep | reject |
| VGGT cameras | 00020942 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | 0.07 | better | reject | keep |
| VGGT cameras | 00020942 | 4 | round_02_kept/mask_fit | round_04_rejected | -0.001 | tie | reject | keep |
| VGGT cameras | 00020942 | 5 | round_02_kept/mask_fit | round_05_rejected | 0.012 | tie | reject | reject |
| VGGT cameras | 00020942 | 6 | round_02_kept/mask_fit | round_06_rejected | 0.085 | better | reject | keep |
| VGGT cameras | 00050635 | 1 | init_fit | round_01_kept/mask_fit | 0.423 | better | keep | reject |
| VGGT cameras | 00050635 | 2 | round_01_kept/mask_fit | round_02_kept/mask_fit | -0.036 | worse | keep | keep |
| VGGT cameras | 00050635 | 3 | round_02_kept/mask_fit | round_03_kept/mask_fit | -0.026 | worse | keep | reject |
| VGGT cameras | 00050635 | 4 | round_03_kept/mask_fit | round_04_rejected/mask_fit | -0.021 | worse | reject | keep |
| VGGT cameras | 00050635 | 5 | round_03_kept/mask_fit | round_05_rejected | 0.025 | better | reject | keep |
| VGGT cameras | 00050635 | 6 | round_03_kept/mask_fit | round_06_rejected | -0.0 | tie | reject | keep |
| VGGT cameras | 00051954 | 1 | init | round_01_kept | -0.033 | worse | keep | reject |
| VGGT cameras | 00051954 | 2 | round_01_kept | round_02_rejected | 0.078 | better | reject | reject |
| VGGT cameras | 00051954 | 3 | round_01_kept | round_03_rejected | 0.088 | better | reject | reject |
| VGGT cameras | 00051954 | 4 | round_01_kept | round_04_rejected | 0.094 | better | reject | reject |
| VGGT cameras | 00051954 | 5 | round_01_kept | round_05_kept | 0.021 | better | keep | keep |
| VGGT cameras | 00051954 | 6 | round_05_kept | round_06_rejected | -0.047 | worse | reject | keep |
| VGGT cameras | 00094071 | 1 | init_fit | round_01_rejected/mask_fit | 0.069 | better | reject | keep |
| VGGT cameras | 00094071 | 2 | init_fit | round_02_kept/mask_fit | 0.001 | tie | keep | reject |
| VGGT cameras | 00094071 | 3 | round_02_kept/mask_fit | round_03_rejected/mask_fit | -0.033 | worse | reject | reject |
| VGGT cameras | 00094071 | 4 | round_02_kept/mask_fit | round_04_rejected | 0.051 | better | reject | reject |
| VGGT cameras | 00094071 | 5 | round_02_kept/mask_fit | round_05_rejected/mask_fit | -0.059 | worse | reject | reject |
| VGGT cameras | 00094071 | 6 | round_02_kept/mask_fit | round_06_rejected | -0.045 | worse | reject | keep |
| VGGT cameras | 00103629 | 1 | init_fit | round_01_kept/mask_fit | -0.071 | worse | keep | keep |
| VGGT cameras | 00103629 | 2 | round_01_kept/mask_fit | round_02_kept | 0.019 | tie | keep | keep |
| VGGT cameras | 00103629 | 3 | round_02_kept | round_03_kept/mask_fit | 0.037 | better | keep | keep |
| VGGT cameras | 00103629 | 4 | round_03_kept/mask_fit | round_04_kept/mask_fit | 0.066 | better | keep | keep |
| VGGT cameras | 00103629 | 5 | round_04_kept/mask_fit | round_05_rejected | 0.001 | tie | reject | reject |
| VGGT cameras | 00103629 | 6 | round_04_kept/mask_fit | round_06_rejected | 0.023 | better | reject | reject |
