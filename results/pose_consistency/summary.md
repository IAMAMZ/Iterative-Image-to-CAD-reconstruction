# GT-free cross-view consistency of RealCAD cameras

Score = mean over view pairs of (fraction of a view's lifted depth points outside another view's mask + fraction in front of its depth by > 3%); lower is better. Masks: SAM 3. Depth: VGGT. Labels (good / aliased / wrong) use the GT-fit cameras and the mesh symmetries, analysis only.

## Unrefined candidates (does the score see wrong cameras?)

- within-part AUC (ok < wrong), `score`: median 0.986, mean 0.864 over 43 parts
- within-part AUC (ok < wrong), `worst`: median 0.858, mean 0.792 over 43 parts
- GT cameras are the lowest-scoring candidate in 10/49 parts
- one GT camera turned (aliased, 115 cases): scores above GT in 39, median score 0.190 vs GT 0.183
- one GT camera turned (wrong, 320 cases): scores above GT in 284, median score 0.350 vs GT 0.187
- all cameras on one spot: classes {'wrong': 40, 'aliased': 9}; median score 0.495

## Picking among VGGT's cameras and their 90/180/270 deg flips by the score (GT-free)

| | good | aliased | wrong |
|---|---|---|---|
| VGGT as is | 15 | 15 | 19 |
| lowest raw score of the 64 (GT-free) | 9 | 17 | 23 |
| refine VGGT + top 8 flips, lowest refined score (GT-free) | 13 | 19 | 17 |
| best refined candidate (oracle) | 14 | 21 | 14 |
| GT cameras after the same refinement | 43 | 1 | 5 |

Score as a GT-free flag across parts (AUC, ok parts score lower): VGGT as is 0.933; picked 0.856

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
| 00015793 | aliased | 0.083 | aliased (as is) | 0.003 | 0.110 | 0.081 (good) | 9/9 |
| 00015961 | aliased | 0.545 | aliased (0/0/180) | 0.020 | 0.160 | 0.037 (good) | 1/9 |
| 00015962 | wrong | 0.649 | wrong (0/180/0) | 0.196 | 0.225 | 0.028 (good) | 0/9 |
| 00016271 | wrong | 0.711 | wrong (0/90/0) | 0.236 | 0.377 | 0.063 (good) | 0/9 |
| 00016307 | aliased | 0.211 | aliased (180/0/180) | 0.009 | 0.311 | 0.014 (good) | 8/9 |
| 00016424 | good | 0.011 | good (as is) | 0.001 | 0.072 | 0.000 (good) | 2/9 |
| 00017091 | good | 0.505 | good (as is) | 0.121 | 0.187 | 0.072 (good) | 1/9 |
| 00017140 | good | 0.082 | good (as is) | 0.056 | 0.353 | 0.013 (good) | 1/9 |
| 00017160 | good | 0.167 | aliased (0/0/180) | 0.013 | 0.034 | 0.010 (good) | 8/9 |
| 00017284 | good | 0.021 | good (as is) | 0.001 | 0.038 | 0.003 (good) | 1/9 |
| 00017308 | aliased | 0.046 | aliased (180/180/0) | 0.003 | 0.040 | 0.008 (good) | 8/9 |
| 00017363 | good | 0.009 | good (as is) | 0.007 | 0.018 | 0.009 (good) | 1/9 |
| 00017454 | aliased | 0.103 | aliased (0/180/0) | 0.019 | 0.135 | 0.086 (good) | 8/9 |
| 00017462 | good | 0.015 | good (as is) | 0.015 | 0.229 | 0.028 (good) | 1/9 |
| 00017637 | good | 0.004 | good (as is) | 0.003 | 0.023 | 0.002 (good) | 1/9 |
| 00020942 | wrong | 0.873 | wrong (270/0/270) | 0.538 | 0.251 | 0.092 (good) | 0/9 |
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
| 00091649 | wrong | 0.709 | aliased (90/0/180) | 0.027 | 0.267 | 0.064 (good) | 1/9 |
| 00092611 | aliased | 0.830 | aliased (180/0/0) | 0.105 | 0.181 | 0.052 (good) | 3/9 |
| 00092773 | aliased | 0.234 | aliased (180/0/180) | 0.021 | 0.219 | 0.035 (good) | 3/9 |
| 00094071 | aliased | 0.352 | aliased (180/90/90) | 0.058 | 0.228 | 0.050 (good) | 6/9 |
| 00101787 | good | 0.121 | good (as is) | 0.004 | 0.049 | 0.005 (good) | 2/4 |
| 00106978 | wrong | 0.602 | wrong (as is) | 0.007 | 0.409 | 0.044 (wrong) | 0/9 |
| 00113091 | wrong | 0.623 | wrong (0/180/0) | 0.241 | 1.000 | 0.294 (wrong) | 0/9 |
| 00115555 | wrong | 0.754 | wrong (0/0/180) | 0.174 | 0.132 | 0.043 (good) | 0/9 |
