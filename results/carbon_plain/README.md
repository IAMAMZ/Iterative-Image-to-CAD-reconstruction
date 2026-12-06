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
