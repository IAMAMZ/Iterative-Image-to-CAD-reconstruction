# Stopping by the number of edits done

When to stop the loop: per round (and per edits kept so far), how likely is Gemini's edit to be truly better than the program kept so far, how often the judge keeps good / bad edits, and the realised gain of the kept program. Uses the GT score (aln) of every program in the live runs with the fixed depth-box sizes: dbjudge2 + dbjudge42 (judge: depth box, --box-tie 0.03) and boxsil (box + 2 x outline). All Gemini 3.8 Flash, same starting programs. good / bad = aln change vs the kept program > +0.02 / < -0.02. Parts with a non-watertight (aln = 0) program in that run are left out. 

Stopping by the number of edits done (as by_round.py, same runs and parts): 1. by edits kept so far, and by rounds since the last kept edit (rejections in a row): chance the next edit is    good, and the realised gain; 2. stopping rules replayed on the real trajectories (stopping only cuts a run short, so this is exact):    final mean aln, edits (Gemini calls) used, and share of the full 6-round gain kept. 

## depth box (46 parts)

### By edits kept so far

| kept so far | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 114 | 3 | 27% | 37% | +0.103 / -0.098 | 53% / 39% | +0.0044 | +0.0278 |
| 1 | 93 | 2 | 31% | 29% | +0.080 / -0.081 | 39% / 12% | +0.0078 | +0.0245 |
| 2 | 47 | 1 | 28% | 24% | +0.058 / -0.056 | 46% / 27% | +0.0073 | +0.0163 |
| 3 | 15 | 0 | 7% | 53% | +0.037 / -0.064 | 0% / 25% | -0.0034 | +0.0025 |
| 4+ | 2 | 0 | 50% | 50% | +0.062 / -0.028 | 100% / 0% | +0.0311 | +0.0311 |

### By rejections in a row (rounds since the last kept edit)

| rejections in a row | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 118 | 0 | 30% | 33% | +0.102 / -0.103 | 57% / 26% | +0.0121 | +0.0301 |
| 1 | 68 | 1 | 21% | 39% | +0.066 / -0.061 | 29% / 27% | +0.0001 | +0.0137 |
| 2 | 46 | 2 | 30% | 34% | +0.073 / -0.068 | 54% / 27% | +0.0008 | +0.0215 |
| 3 | 21 | 0 | 24% | 24% | +0.092 / -0.098 | 20% / 40% | -0.0007 | +0.0220 |
| 4+ | 18 | 3 | 40% | 13% | +0.047 / -0.072 | 33% / 50% | +0.0059 | +0.0186 |

### Stopping rules

One-shot 0.677; full 6 rounds 0.710 (+0.034).

| rule | final mean aln | gain vs one-shot | share of full gain | edits used per part | share of edits |
|---|---|---|---|---|---|
| stop after round 1 | 0.685 | +0.008 | 25% | 1.0 | 17% |
| stop after round 2 | 0.701 | +0.024 | 71% | 2.0 | 34% |
| stop after round 3 | 0.701 | +0.025 | 73% | 3.0 | 51% |
| stop after round 4 | 0.704 | +0.027 | 80% | 4.0 | 68% |
| stop after round 5 | 0.702 | +0.025 | 75% | 5.0 | 84% |
| stop after round 6 | 0.710 | +0.034 | 100% | 5.9 | 100% |
| stop after 1 kept edits | 0.687 | +0.011 | 31% | 2.5 | 42% |
| stop after 2 kept edits | 0.703 | +0.026 | 78% | 4.5 | 76% |
| stop after 3 kept edits | 0.710 | +0.033 | 99% | 5.5 | 94% |
| stop after 1 rejections in a row | 0.699 | +0.022 | 67% | 1.7 | 29% |
| stop after 2 rejections in a row | 0.703 | +0.026 | 79% | 3.3 | 57% |
| stop after 3 rejections in a row | 0.704 | +0.027 | 81% | 4.9 | 83% |
| stop after 2 kept or 2 rejections in a row | 0.701 | +0.024 | 71% | 2.5 | 43% |
| stop after 3 kept or 3 rejections in a row | 0.704 | +0.027 | 80% | 4.5 | 76% |

## boxsil (45 parts)

### By edits kept so far

| kept so far | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 106 | 2 | 26% | 43% | +0.087 / -0.093 | 67% / 11% | +0.0125 | +0.0226 |
| 1 | 90 | 1 | 18% | 30% | +0.051 / -0.079 | 38% / 11% | +0.0026 | +0.0092 |
| 2 | 40 | 1 | 15% | 28% | +0.051 / -0.067 | 83% / 18% | +0.0020 | +0.0079 |
| 3 | 15 | 0 | 7% | 20% | +0.026 / -0.115 | 0% / 0% | -0.0000 | +0.0017 |
| 4+ | 9 | 0 | 0% | 33% | +0.000 / -0.080 | nan% / 0% | +0.0006 | +0.0000 |

### By rejections in a row (rounds since the last kept edit)

| rejections in a row | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 126 | 0 | 17% | 35% | +0.074 / -0.112 | 68% / 9% | +0.0082 | +0.0129 |
| 1 | 68 | 2 | 18% | 33% | +0.068 / -0.069 | 58% / 5% | +0.0054 | +0.0123 |
| 2 | 34 | 2 | 22% | 47% | +0.073 / -0.053 | 14% / 27% | -0.0052 | +0.0160 |
| 3 | 19 | 0 | 26% | 32% | +0.064 / -0.048 | 60% / 17% | +0.0094 | +0.0168 |
| 4+ | 13 | 0 | 31% | 15% | +0.058 / -0.047 | 75% / 0% | +0.0166 | +0.0179 |

### Stopping rules

One-shot 0.674; full 6 rounds 0.710 (+0.036).

| rule | final mean aln | gain vs one-shot | share of full gain | edits used per part | share of edits |
|---|---|---|---|---|---|
| stop after round 1 | 0.697 | +0.022 | 63% | 1.0 | 17% |
| stop after round 2 | 0.700 | +0.026 | 72% | 2.0 | 35% |
| stop after round 3 | 0.701 | +0.027 | 74% | 3.0 | 52% |
| stop after round 4 | 0.703 | +0.029 | 80% | 3.9 | 68% |
| stop after round 5 | 0.705 | +0.031 | 86% | 4.8 | 84% |
| stop after round 6 | 0.710 | +0.036 | 100% | 5.8 | 100% |
| stop after 1 kept edits | 0.703 | +0.029 | 80% | 2.4 | 41% |
| stop after 2 kept edits | 0.708 | +0.034 | 95% | 4.4 | 75% |
| stop after 3 kept edits | 0.710 | +0.036 | 100% | 5.2 | 91% |
| stop after 1 rejections in a row | 0.700 | +0.026 | 72% | 1.8 | 31% |
| stop after 2 rejections in a row | 0.705 | +0.031 | 86% | 3.6 | 62% |
| stop after 3 rejections in a row | 0.699 | +0.025 | 70% | 4.8 | 82% |
| stop after 2 kept or 2 rejections in a row | 0.701 | +0.027 | 74% | 2.6 | 44% |
| stop after 3 kept or 3 rejections in a row | 0.699 | +0.025 | 70% | 4.2 | 73% |

## both (91 parts)

### By edits kept so far

| kept so far | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 220 | 5 | 27% | 40% | +0.095 / -0.095 | 60% / 24% | +0.0083 | +0.0253 |
| 1 | 183 | 3 | 24% | 29% | +0.069 / -0.080 | 39% / 11% | +0.0052 | +0.0169 |
| 2 | 87 | 2 | 22% | 26% | +0.056 / -0.061 | 58% / 23% | +0.0049 | +0.0124 |
| 3 | 30 | 0 | 7% | 37% | +0.032 / -0.078 | 0% / 18% | -0.0017 | +0.0021 |
| 4+ | 11 | 0 | 9% | 36% | +0.062 / -0.067 | 100% / 0% | +0.0061 | +0.0057 |

### By rejections in a row (rounds since the last kept edit)

| rejections in a row | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |
|---|---|---|---|---|---|---|---|---|
| 0 | 244 | 0 | 23% | 34% | +0.091 / -0.108 | 61% / 17% | +0.0101 | +0.0213 |
| 1 | 136 | 3 | 20% | 36% | +0.067 / -0.065 | 42% / 17% | +0.0028 | +0.0130 |
| 2 | 80 | 4 | 26% | 39% | +0.073 / -0.061 | 40% / 27% | -0.0017 | +0.0192 |
| 3 | 40 | 0 | 25% | 28% | +0.078 / -0.070 | 40% / 27% | +0.0041 | +0.0195 |
| 4+ | 31 | 3 | 36% | 14% | +0.051 / -0.060 | 50% / 25% | +0.0109 | +0.0183 |

### Stopping rules

One-shot 0.675; full 6 rounds 0.710 (+0.035).

| rule | final mean aln | gain vs one-shot | share of full gain | edits used per part | share of edits |
|---|---|---|---|---|---|
| stop after round 1 | 0.691 | +0.015 | 44% | 1.0 | 17% |
| stop after round 2 | 0.700 | +0.025 | 72% | 2.0 | 34% |
| stop after round 3 | 0.701 | +0.026 | 73% | 3.0 | 51% |
| stop after round 4 | 0.703 | +0.028 | 80% | 3.9 | 68% |
| stop after round 5 | 0.704 | +0.028 | 81% | 4.9 | 84% |
| stop after round 6 | 0.710 | +0.035 | 100% | 5.8 | 100% |
| stop after 1 kept edits | 0.695 | +0.020 | 56% | 2.4 | 41% |
| stop after 2 kept edits | 0.705 | +0.030 | 86% | 4.4 | 76% |
| stop after 3 kept edits | 0.710 | +0.035 | 99% | 5.4 | 92% |
| stop after 1 rejections in a row | 0.700 | +0.024 | 69% | 1.7 | 30% |
| stop after 2 rejections in a row | 0.704 | +0.029 | 82% | 3.5 | 59% |
| stop after 3 rejections in a row | 0.702 | +0.026 | 75% | 4.8 | 82% |
| stop after 2 kept or 2 rejections in a row | 0.701 | +0.025 | 73% | 2.5 | 44% |
| stop after 3 kept or 3 rejections in a row | 0.701 | +0.026 | 75% | 4.4 | 75% |

