# VLM judge (--arm premise), Gemini 3.8 Flash, 49 test parts

> Rescored 2026-12-09: these aln numbers use mesh booleans, which gave 0 to valid solids with non-watertight meshes. `results/cad_iou/README.md` has the same tables with those programs scored on their CAD solids (all 49 parts).

Same starting programs as boxsil and the depth-box loop (`results/boxsil/init49`: Flash one-shots). Gemini
edits from the renders, then Gemini itself compares the photo grid with the old and new renders (side randomised)
and picks one. 6 rounds, `--bbox-from masks --no-weights` (`launch.sh`). Renders use the estimated
(consistency-picked) target cameras; `--arm premise` cannot run with `--camfree`. One difference from boxsil: up to 2
build repairs per edit (boxsil ran `--repairs 0`).

Run 2026-12-08 13:57–16:14, all 49 parts finished, **$16.05** (Flash list price, $0.33 per part).
Score: `aln` = 3D IoU after a similarity alignment to the GT (analysis only). `python results/vlmjudge/evaluate.py`
→ `README_scores.md` (per part), `scores.csv`, `decisions.csv`.

## Final scores, same 45 parts as `results/boxsil/compare.md`

(left out, aln = 0 somewhere: 00011604, 00014960, 00016271, 00081261)

| loop | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot |
|---|---|---|---|
| one-shot | 0.676 | | |
| depth box | 0.713 | +0.037 ± 0.021 | 22/10/13 |
| boxsil (box + 2 × outline) | 0.708 | +0.032 ± 0.013 | 18/20/7 |
| **VLM judge** | **0.668** | **−0.008 ± 0.021** | 13/18/14 |

VLM − boxsil per part: −0.040 ± 0.017, W/T/L 10/12/23. Gemini's edits were not worse: the best program seen in
the VLM run averages 0.757 vs 0.740 in the boxsil run. The judge failed to keep them.
On all 49 parts: 0.649 → 0.628 (−0.021 ± 0.032); 00011604 ended non-watertight (aln 0).

## How good was the judge

Every edit the VLM judged, scored by three judges on the same (current program, edit) pair. Decisive = aln moves by
more than 0.02 (111 of 234 edits).

| judge | calls right | better edits kept | worse edits rejected | kept overall | loop final aln (45 parts) | Gemini price, 49 parts |
|---|---|---|---|---|---|---|
| one-shot = keep nothing | 66/111 (59%) | 0/45 | 66/66 | 0/234 | 0.676 | ≈ $4.70 (one-shot only, ≈ $0.10/part) |
| VLM (made the decisions) | 61/111 (55%) | 23/45 | 38/66 | 110/234 | 0.668 | + $16.05 loop ($0.33/part) |
| outline + depth, estimated cameras (logged, not used) | 65/111 (59%) | 21/45 | 44/66 | 92/234 | – (no loop on these starts) | $0 (local) |
| box + 2 × outline, replayed offline | **76/111 (68%)** | 28/45 | 48/66 | 94/234 | 0.708 (its own loop) | + $18.11 loop ($0.37/part) |

One-shot price: token counts of the kept one-shot of 42 parts × list price, $0.096/part (failed first tries not
counted). Loop prices are on top of it. The box + outline judge itself costs nothing in tokens (about 30 s of CPU per
program); the VLM judge's tokens cannot be split from the edit's in the logs. Both loops cost about $0.063 per round.
The boxsil loop final is from its own run (its own edits); the replay row's calls are on the VLM run's edits.

- The VLM is close to a coin flip (55%). It keeps 42% of worse edits (28/66), where boxsil keeps 27%.
- By kind of edit, the VLM was right on 42/72 dimensional, 15/26 structural and 3/9 positional edits.
- When boxsil agrees with the VLM (62/111) the call is right 44 times (71%). So a second opinion would not rescue
  the VLM.
- Boxsil scores lower here (68%) than in its own run (77%), because these are harder pairs: edits made without
  residual feedback and judged at estimated cameras.
- The log's `verdict` field (beneficial/neutral/harmful) comes from the unaligned in-loop 3D IoU. That is mostly 0
  on photo targets, so it says nothing and is not used here.

## The old judge on the boxsil run's edits

`python results/boxsil/oldjudge_replay.py` → `results/boxsil/oldjudge.md`. Each program is re-rendered at the
estimated cameras and judged by `geo_accept` (outline + depth, no view weights), on the same 145 decisive edits as
the weight table.

| rule | calls right |
|---|---|
| outline + depth, estimated cameras (old judge) | 58.6% |
| box only | 70.3% |
| outline only (free poses) | 71.0% |
| box + 0.5 × outline | 75.9% |
| box + 1 × outline | 75.9% |
| box + 2 × outline (what ran) | 77.2% |
| box + 3 × outline | 77.9% |
| box + 5 × outline | 76.6% |
