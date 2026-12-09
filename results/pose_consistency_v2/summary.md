# GT-free cross-view consistency of RealCAD cameras

Score = mean over view pairs of (fraction of a view's lifted depth points outside another view's mask + fraction in front of its depth by > 3%); lower is better. Masks: SAM 3. Depth: VGGT. Labels (good / aliased / wrong) use the GT-fit cameras and the mesh symmetries, analysis only.

## Unrefined candidates (does the score see wrong cameras?)

- within-part AUC (ok < wrong), `score`: median 0.956, mean 0.850 over 44 parts
- within-part AUC (ok < wrong), `worst`: median 0.831, mean 0.777 over 44 parts
- GT cameras are the lowest-scoring candidate in 9/50 parts
- one GT camera turned (aliased, 117 cases): scores above GT in 41, median score 0.186 vs GT 0.183
- one GT camera turned (wrong, 333 cases): scores above GT in 290, median score 0.346 vs GT 0.219
- all cameras on one spot: classes {'wrong': 42, 'aliased': 8}; median score 0.494

## Picking among VGGT's cameras and their 90/180/270 deg flips by the score (GT-free)

| | good | aliased | wrong |
|---|---|---|---|
| VGGT as is | 15 | 16 | 19 |
| lowest raw score of the 64 (GT-free) | 9 | 18 | 23 |
| refine VGGT + top 8 flips, lowest refined score (GT-free) | 12 | 20 | 18 |
| best refined candidate (oracle) | 14 | 21 | 15 |
| GT cameras after the same refinement | 44 | 1 | 5 |

Score as a GT-free flag across parts (AUC, ok parts score lower): VGGT as is 0.925; picked 0.845

## Per part

| part | VGGT | score | picked (refined) | score | GT | GT refined | ok among refined |
|---|---|---|---|---|---|---|---|
| 00000797 | wrong | 0.777 | wrong (0/270/0) | 0.227 | 0.169 | 0.157 (good) | 0/9 |
| 00007186 | good | 0.009 | good (as is) | 0.003 | 0.098 | 0.009 (good) | 1/9 |
| 00010361 | good | 0.484 | good (as is) | 0.077 | 0.283 | 0.095 (good) | 1/9 |
| 00010397 | good | 0.092 | good (as is) | 0.000 | 0.206 | 0.000 (good) | 1/9 |
| 00011050 | good | 0.437 | aliased (0/0/180) | 0.028 | 0.155 | 0.024 (good) | 3/9 |
| 00011412 | aliased | 0.728 | aliased (180/180/180) | 0.311 | 0.978 | 0.356 (wrong) | 8/9 |
| 00011553 | aliased | 0.504 | aliased (0/0/180) | 0.000 | 0.424 | 0.035 (aliased) | 9/9 |
| 00011604 | wrong | 0.690 | wrong (0/90/180) | 0.236 | 0.974 | 0.363 (wrong) | 0/9 |
| 00014960 | wrong | 0.552 | wrong (0/90/90) | 0.188 | 0.094 | 0.033 (good) | 0/9 |
| 00015400 | wrong | 0.865 | wrong (180/0/180) | 0.225 | 0.159 | 0.116 (good) | 0/9 |
| 00015588 | wrong | 0.668 | aliased (0/0/270) | 0.092 | 0.291 | 0.057 (good) | 2/9 |
| 00015690 | good | 0.450 | good (as is) | 0.159 | 0.135 | 0.012 (good) | 1/9 |
| 00015793 | aliased | 0.206 | aliased (as is) | 0.011 | 0.109 | 0.113 (good) | 9/9 |
| 00015961 | aliased | 0.545 | aliased (0/0/180) | 0.020 | 0.160 | 0.037 (good) | 1/9 |
| 00015962 | wrong | 0.634 | good (0/180/0) | 0.131 | 0.222 | 0.031 (good) | 1/9 |
| 00016271 | wrong | 0.711 | wrong (0/90/0) | 0.236 | 0.377 | 0.063 (good) | 0/9 |
| 00016307 | aliased | 0.211 | aliased (180/0/180) | 0.009 | 0.311 | 0.014 (good) | 8/9 |
| 00016424 | good | 0.011 | good (as is) | 0.001 | 0.072 | 0.000 (good) | 2/9 |
| 00017091 | good | 0.496 | wrong (0/180/0) | 0.209 | 0.214 | 0.049 (good) | 0/9 |
| 00017140 | good | 0.082 | good (as is) | 0.056 | 0.353 | 0.013 (good) | 1/9 |
| 00017160 | good | 0.167 | aliased (0/0/180) | 0.013 | 0.034 | 0.010 (good) | 8/9 |
| 00017284 | good | 0.021 | good (as is) | 0.001 | 0.038 | 0.003 (good) | 1/9 |
| 00017308 | aliased | 0.046 | aliased (180/180/0) | 0.003 | 0.040 | 0.008 (good) | 8/9 |
| 00017363 | good | 0.009 | good (as is) | 0.007 | 0.018 | 0.009 (good) | 1/9 |
| 00017454 | aliased | 0.103 | aliased (0/180/0) | 0.019 | 0.135 | 0.086 (good) | 8/9 |
| 00017462 | good | 0.015 | good (as is) | 0.015 | 0.229 | 0.028 (good) | 1/9 |
| 00017637 | good | 0.004 | good (as is) | 0.003 | 0.023 | 0.002 (good) | 1/9 |
| 00020942 | wrong | 0.907 | wrong (270/0/180) | 0.323 | 0.255 | 0.093 (good) | 0/9 |
| 00026341 | wrong | 0.310 | wrong (0/180/0) | 0.000 | 0.321 | 0.001 (good) | 1/9 |
| 00037960 | aliased | 0.309 | aliased (as is) | 0.046 | 0.186 | 0.147 (good) | 9/9 |
| 00045236 | wrong | 0.839 | wrong (90/180/0) | 0.172 | 0.183 | 0.046 (good) | 0/9 |
| 00047996 | good | 0.169 | good (as is) | 0.011 | 0.097 | 0.018 (good) | 1/9 |
| 00050635 | wrong | 0.865 | wrong (180/0/180) | 0.222 | 0.373 | 0.120 (good) | 0/9 |
| 00051954 | aliased | 0.541 | aliased (180/270/180) | 0.031 | 0.103 | 0.073 (good) | 9/9 |
| 00052829 | wrong | 0.527 | wrong (180/180/180) | 0.040 | 0.317 | 0.048 (good) | 1/9 |
| 00068811 | aliased | 0.413 | aliased (180/180/180) | 0.013 | 0.121 | 0.002 (good) | 7/9 |
| 00078629 | aliased | 0.356 | aliased (180/180/0) | 0.050 | 0.150 | 0.117 (good) | 9/9 |
| 00081261 | wrong | 0.767 | wrong (180/0/180) | 0.172 | 0.245 | 0.114 (good) | 1/9 |
| 00082178 | wrong | 0.649 | wrong (180/0/0) | 0.166 | 0.790 | 0.172 (wrong) | 0/9 |
| 00084665 | aliased | 0.049 | aliased (180/0/180) | 0.008 | 0.176 | 0.013 (good) | 8/9 |
| 00088279 | wrong | 0.772 | wrong (0/180/180) | 0.093 | 0.302 | 0.075 (good) | 0/9 |
| 00091649 | aliased | 0.576 | aliased (as is) | 0.018 | 0.259 | 0.080 (good) | 3/9 |
| 00092611 | aliased | 0.830 | aliased (180/0/0) | 0.105 | 0.181 | 0.052 (good) | 3/9 |
| 00092773 | aliased | 0.234 | aliased (180/0/180) | 0.021 | 0.219 | 0.035 (good) | 3/9 |
| 00094071 | aliased | 0.352 | aliased (180/90/90) | 0.058 | 0.228 | 0.050 (good) | 6/9 |
| 00101787 | good | 0.191 | aliased (180/0/0) | 0.007 | 0.081 | 0.051 (good) | 4/9 |
| 00103629 | wrong | 0.538 | wrong (180/0/90) | 0.047 | 0.252 | 0.156 (good) | 0/9 |
| 00106978 | wrong | 0.602 | wrong (as is) | 0.007 | 0.409 | 0.044 (wrong) | 0/9 |
| 00113091 | wrong | 0.623 | wrong (0/180/0) | 0.241 | 1.000 | 0.294 (wrong) | 0/9 |
| 00115555 | wrong | 0.763 | wrong (180/90/0) | 0.176 | 0.240 | 0.084 (good) | 0/9 |
