# When to stop: chance of a good edit by round

When to stop the loop: per round (and per edits kept so far), how likely is Gemini's edit to be truly better than the program kept so far, how often the judge keeps good / bad edits, and the realised gain of the kept program. Uses the GT score (aln) of every program in the live runs with the fixed depth-box sizes: dbjudge2 + dbjudge42 (judge: depth box, --box-tie 0.03) and boxsil (box + 2 x outline). All Gemini 3.8 Flash, same starting programs. good / bad = aln change vs the kept program > +0.02 / < -0.02. Parts with a non-watertight (aln = 0) program in that run are left out. 

## depth box (46 parts)

### By round

| round | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 1 | 46 | 0 | 30% | 41% | +0.133 / -0.118 | 57% / 42% | +0.0085 | +0.0404 |
| 2 | 46 | 0 | 33% | 35% | +0.095 / -0.082 | 53% / 25% | +0.0154 | +0.0309 |
| 3 | 46 | 1 | 31% | 31% | +0.073 / -0.082 | 43% / 29% | +0.0006 | +0.0227 |
| 4 | 45 | 0 | 20% | 27% | +0.075 / -0.078 | 33% / 8% | +0.0024 | +0.0151 |
| 5 | 45 | 2 | 26% | 33% | +0.052 / -0.066 | 27% / 36% | -0.0018 | +0.0133 |
| 6 | 43 | 3 | 25% | 30% | +0.061 / -0.060 | 60% / 17% | +0.0096 | +0.0153 |
| all | 271 | 6 | 28% | 33% | +0.084 / -0.083 | 47% / 28% | +0.0058 | +0.0233 |

### By edits kept before this round

| kept before | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 114 | 3 | 27% | 37% | +0.103 / -0.098 | 53% / 39% | +0.0044 | +0.0278 |
| 1 | 93 | 2 | 31% | 29% | +0.080 / -0.081 | 39% / 12% | +0.0078 | +0.0245 |
| 2 | 47 | 1 | 28% | 24% | +0.058 / -0.056 | 46% / 27% | +0.0073 | +0.0163 |
| 3 | 15 | 0 | 7% | 53% | +0.037 / -0.064 | 0% / 25% | -0.0034 | +0.0025 |
| 4+ | 2 | 0 | 50% | 50% | +0.062 / -0.028 | 100% / 0% | +0.0311 | +0.0311 |

### Mean aln of the kept program after each round

| after round | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| mean | 0.677 | 0.685 | 0.701 | 0.701 | 0.704 | 0.702 | 0.710 |
| gain that round | | +0.008 | +0.015 | +0.001 | +0.002 | -0.002 | +0.008 |

## boxsil (45 parts)

### By round

| round | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 1 | 45 | 0 | 29% | 40% | +0.098 / -0.142 | 77% / 6% | +0.0225 | +0.0282 |
| 2 | 45 | 1 | 20% | 43% | +0.062 / -0.077 | 56% / 11% | +0.0034 | +0.0126 |
| 3 | 44 | 2 | 14% | 40% | +0.072 / -0.068 | 50% / 12% | +0.0008 | +0.0103 |
| 4 | 42 | 0 | 21% | 31% | +0.051 / -0.044 | 56% / 31% | +0.0026 | +0.0108 |
| 5 | 42 | 0 | 12% | 29% | +0.041 / -0.085 | 20% / 0% | +0.0022 | +0.0049 |
| 6 | 42 | 1 | 20% | 24% | +0.073 / -0.088 | 62% / 10% | +0.0054 | +0.0142 |
| all | 260 | 4 | 20% | 35% | +0.070 / -0.086 | 58% / 11% | +0.0063 | +0.0137 |

### By edits kept before this round

| kept before | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 106 | 2 | 26% | 43% | +0.087 / -0.093 | 67% / 11% | +0.0125 | +0.0226 |
| 1 | 90 | 1 | 18% | 30% | +0.051 / -0.079 | 38% / 11% | +0.0026 | +0.0092 |
| 2 | 40 | 1 | 15% | 28% | +0.051 / -0.067 | 83% / 18% | +0.0020 | +0.0079 |
| 3 | 15 | 0 | 7% | 20% | +0.026 / -0.115 | 0% / 0% | -0.0000 | +0.0017 |
| 4+ | 9 | 0 | 0% | 33% | +0.000 / -0.080 | nan% / 0% | +0.0006 | +0.0000 |

### Mean aln of the kept program after each round

| after round | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| mean | 0.674 | 0.697 | 0.700 | 0.701 | 0.703 | 0.705 | 0.710 |
| gain that round | | +0.022 | +0.003 | +0.001 | +0.002 | +0.002 | +0.005 |

## both (91 parts)

### By round

| round | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 1 | 91 | 0 | 30% | 41% | +0.116 / -0.129 | 67% / 24% | +0.0154 | +0.0344 |
| 2 | 91 | 1 | 27% | 39% | +0.082 / -0.079 | 54% / 17% | +0.0095 | +0.0220 |
| 3 | 90 | 3 | 23% | 36% | +0.073 / -0.074 | 45% / 19% | +0.0007 | +0.0167 |
| 4 | 87 | 0 | 21% | 29% | +0.063 / -0.060 | 44% / 20% | +0.0025 | +0.0130 |
| 5 | 87 | 2 | 19% | 31% | +0.049 / -0.075 | 25% / 19% | +0.0002 | +0.0091 |
| 6 | 85 | 4 | 22% | 27% | +0.066 / -0.073 | 61% / 14% | +0.0075 | +0.0147 |
| all | 531 | 10 | 24% | 34% | +0.079 / -0.085 | 51% / 19% | +0.0061 | +0.0186 |

### By edits kept before this round

| kept before | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 220 | 5 | 27% | 40% | +0.095 / -0.095 | 60% / 24% | +0.0083 | +0.0253 |
| 1 | 183 | 3 | 24% | 29% | +0.069 / -0.080 | 39% / 11% | +0.0052 | +0.0169 |
| 2 | 87 | 2 | 22% | 26% | +0.056 / -0.061 | 58% / 23% | +0.0049 | +0.0124 |
| 3 | 30 | 0 | 7% | 37% | +0.032 / -0.078 | 0% / 18% | -0.0017 | +0.0021 |
| 4+ | 11 | 0 | 9% | 36% | +0.062 / -0.067 | 100% / 0% | +0.0061 | +0.0057 |

### Mean aln of the kept program after each round

| after round | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| mean | 0.675 | 0.691 | 0.700 | 0.701 | 0.703 | 0.704 | 0.710 |
| gain that round | | +0.015 | +0.009 | +0.001 | +0.002 | +0.000 | +0.007 |

