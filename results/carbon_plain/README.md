# Carbon one-shot from the 4 photos only

`oneshot.py gemini-4-carbon 00017637 00010397` (2026-12-05 evening): Carbon sees only the 4 raw photos
(`renders/v1..v4.png`, 512x512) and a short prompt; no camera poses, masks, depth maps or measured size, no edit rounds.
64k output cap, 30-min deadline, VERTEX_NO_RETRY=1. Score `aln` = 3D IoU after similarity alignment to the GT.

| part | photos only | one-shot with poses + mask-hull size (`results/carbon_oneshot`) | Flash one-shot (with all inputs) |
|---|---|---|---|
| 00017637 | 0.667 | 0.973 | 0.388 |
| 00010397 | 0.953 | 0.953 | 0.458 |

- 00017637: right shape (C-channel, same wall-to-height ratio), wrong proportions: height/length 0.67 vs 0.80.
- 00010397: a different program from last night's (bent plate, 2 legs) that scores the same 0.953.
- Cost: 00017637 4.5k in / 17k out tokens, ~$0.37, 4.5 min; 00010397 42k in / 52k out, ~$1.21, 12.4 min.
- 3D: `../carbon_oneshot/viewer_plain.html` (serve `results/` over http; three.js from a CDN).

## 4 more parts (`launch4.sh`, 2026-12-05 21:35â€“22:50): photos only vs the first run's inputs (round 0 only)

| part | Flash one-shot | Carbon, photos only | Carbon, first-run inputs |
|---|---|---|---|
| 00010361 | 0.442 | 0.750 (30k out) | **0.793** (6.6k out) |
| 00052829 | 0.636 | **0.724** (42k out) | no answer: thought to the 64k cap (~$1.3) |
| 00007186 | 0.740 | 0.947 (30k out) | **0.967** (41k out) |
| 00016424 | 0.862 | **0.912** (29k out) | 0.777 (31k out) |

- The run stopped on the 00052829 cut-off (stop rule); 00007186 and 00016424 ran 2026-12-06 07:30–08:15 (`PARTS=... I0=5`).
- An earlier stop was a false alarm: the pattern `504` matched the token count "41504"; fixed, then resumed.
- 00052829 photos-only again reported exactly 41,782 input tokens (as 00010397): cause unknown.

## All 6 parts

| part | Flash one-shot | Carbon, photos only | Carbon, first-run inputs |
|---|---|---|---|
| 00017637 | 0.388 | 0.667 | **0.973** |
| 00010397 | 0.458 | 0.953 | 0.953 |
| 00010361 | 0.442 | 0.750 | **0.793** |
| 00052829 | 0.636 | **0.724** | no answer (64k cap) |
| 00007186 | 0.740 | 0.947 | **0.967** |
| 00016424 | 0.862 | **0.912** | 0.777 |
| mean, 5 parts with both | 0.578 | 0.846 | 0.893 |

3D of every program (aligned to the GT): `../carbon_oneshot/viewer.html`.
