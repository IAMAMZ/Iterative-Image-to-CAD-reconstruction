# --camfree loop, 8 parts (2026-12-03)

Targets `realcad_test50_v2_pc` (new SAM masks, re-run VGGT, consistency-picked cameras; no GT). Gemini 3.8 Flash writes round 0 (`init_r0/`) and 6 edit rounds (`launch.sh`). Score: `aln` = 3D IoU after a similarity alignment to the GT CAD (analysis only).

Skipped (Gemini's first program did not build, twice): 00020942.

| part | one-shot (init) | loop final | Δ | best program seen | edits kept |
|---|---|---|---|---|---|
| 00015400 | 0.167 | 0.330 | +0.163 | 0.383 | 2 |
| 00016307 | 0.967 | 0.747 | -0.220 | 0.967 | 3 |
| 00017284 | 0.482 | 0.595 | +0.113 | 0.667 | 2 |
| 00050635 | 0.966 | 0.878 | -0.088 | 0.966 | 2 |
| 00051954 | 0.363 | 0.392 | +0.029 | 0.730 | 4 |
| 00094071 | 0.920 | 0.920 | +0.000 | 0.920 | 0 |
| 00103629 | 0.673 | 0.642 | -0.031 | 0.754 | 1 |
| **mean, 7** | **0.648** | **0.643** | -0.005 | 0.769 | |

Loop vs one-shot W/T/L (|Δ| ≤ 0.02 = tie): 3/1/3.

Per-round keep/reject calls (edits that change aln by more than 0.02): right 17/28 (61%); truly better edits kept 7/14, truly worse rejected 10/14; 10 ties.

Gemini cost: about $2.46 for the 6 edit rounds on 7 parts (run READMEs, $ / part), plus round 0.

## Against the earlier loops (same 7 parts; each loop vs its own one-shot, since the round-0 programs differ)

| loop | cameras / judge | one-shot | loop final | Δ |
|---|---|---|---|---|
| gtfree_vggt (2026-12-02) | VGGT, camera gate, mask fit | 0.643 | 0.593 | -0.050 |
| gtfree_pc (2026-12-02) | picked, camera gate, mask fit | 0.643 | 0.622 | -0.021 |
| **camfree (this run)** | picked v2, free-pose images + judge, no mask fit | 0.648 | 0.643 | **-0.005** |

## Reading

- The camera-free loop roughly ties Gemini's one-shot (-0.005, W/T/L 3/1/3): it no longer loses ground the way the
  camera loops did, but it does not beat the one-shot either. n = 7, one run.
- Gemini still produces better programs than the one it ends with: the best program seen averages 0.769. The judge
  is the limit: 61% right calls live (73% offline), keeping only 7 of 14 truly better edits.
- Biggest loss: 00016307 (0.967 -> 0.747), a kept edit that matched the outlines better but was a worse shape.
- 00020942 was skipped: Gemini's first program did not build (twice).
