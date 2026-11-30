# RealCAD real-photo runs: plan (pre-registered)

Written 2026-11-28, before any evaluation run. Changes after this commit go in **Deviations** at the end, with the reason. Branch `realcad-runs` = main + PR #16 (renderer retry) + PR #17 (Metom's GT-free options) + the fixes and tools below.

## 1. Questions

On real photos, where the masks, cameras and depth are estimated:

1. **Q1. Does the loop still help?** The loop is: agent edits, measured silhouette check keeps or reverts. Compare its final program with Gemini's one-shot program.
2. **Q2. Does the measured gate beat a VLM judge?** The judge is the VLM itself comparing the target photos with renders of the two programs (`premise`; the CADCodeVerify-style arm with verification questions is optional, see Deviations). This is the project's central claim, now under measurement noise.
3. **Q3. How much do the estimated cameras and depth cost?** Compare with the same method given GT-fit cameras and depth, and find where the loss comes from.
4. **Context only:** where these numbers sit next to published results on the same dataset.

## 2. Data

**Dataset.** Our RealCAD data is **OpenRealCAD** (Sun et al. 2026, arXiv 2608.30617; code github.com/sunyh39/RealCAD; data ModelScope `yeguomao/RealCAD`).
- It has 392 DeepCAD models, 3D-printed, each with 4 photos from a fixed camera while the part is turned on a table. Our `data/realcad/all_ids.txt` has the same 392 ids.
- It is **not** CADCrafter's 150-part "RealCAD" set (CVPR 2025), which is not public.

**Parts.** `test50` = the first 50 parts of our seeded test split (`data/realcad/split_meta.json`).
- **Dev:** `00000797` and `00007186` (`data/realcad/test50_dev.txt`). PR #17 was developed on these two, so they are used only for the pilot and left out of every reported number.
- **Evaluation:** the other **48** (`data/realcad/test50_eval.txt`).

**Settings.** Both use the same photos and the same SAM 3 masks (hole-kept), in a frame with the table under the part (+Z up), as the prompts say.

| setting | targets | cameras | depth | uses GT? |
|---|---|---|---|---|
| **img** (the real result) | `realcad_test50` | VGGT, from the photos | VGGT | no (`uses_ground_truth: false`) |
| **cam** (upper bound) | `realcad_test50_gt` | GT CAD mesh fitted to the masks; CAD frame in mm, turned by a quarter or half turn so the table normal is +Z (`frame_rotation` in info.json) | GT mesh, inside the mask | yes |

Build the targets with `uv run python data/realcad_targets.py --split data/realcad/test50` and the same with `--split data/realcad/test50_gt`.

**Measurement quality**, measured 2026-11-28 before any run (`uv run python data/realcad_input_check.py` writes `results/realcad/input_check.{md,csv}`):
- **VGGT's own photo-only self-check:** `ok` 27, `inconsistent_views` 18, `symmetric_or_single_view` 5.
- **VGGT camera vs GT-fit camera of the same photo**, worst view per part:
  - median 100°; **34 of 50 parts have a view off by more than 30°**;
  - by flag (medians): `ok` 10°, `inconsistent_views` 121°, `symmetric_or_single_view` 156°.
- **Camera classes** (pairs of views, no frame registration; corrected 2026-11-29, see Deviations): **good 15** (every pair within 30°; the raw errors split at 28° vs 58°, so the threshold does not matter), **aliased 15** (within 30° only once a view may be turned by a symmetry of the part: VGGT mistook look-alike sides, and on 13 of the 15 it stacked two cameras within 25° of each other, though no two true cameras are closer than 67°), **wrong 19**, 1 view 1. Aliased cameras still let the true part fit every mask, but the views no longer surround it, so they constrain less; they are not harmless.
- **GT-free certificates:** v1 (pre-registered: VGGT flag `ok` and a non-empty hull) keeps 25 parts: 15 good, 7 aliased, 3 wrong. v2 (v1 and every two VGGT cameras at least 25° apart) keeps 16: 15 good, 1 aliased (the same 16 for any threshold from 6° to 31°).
- **Empty visual hull** (cameras and masks contradict each other, so no solid can explain them): **14 of 50** img parts. That is 12 of the 18 `inconsistent_views` parts and 2 of the 27 `ok` parts, one of them dev `00000797`. 0 of 50 cam parts. So the GT-free hull test and VGGT's self-check largely agree.
- **Views:** 48 parts have 4 views, `00101787` has 2 and `00103629` has 1 (the other SAM masks were empty). The cam targets use the same views (they had colour-mask stand-ins for the missing ones; see Deviations).
- **GT:** watertight for all 50 parts in both frames. In `test50_gt`, 3 parts are flagged `check`, meaning the CAD outline runs past the print: `00106978`, `00088279`, `00026341`.

So in the img setting, camera estimation fails outright on about a third to a half of the parts. The analysis is built around this (§5, §6).

## 3. Method and baselines

| | |
|---|---|
| Model | `gemini-3.8-flash` on Vertex, `VERTEX_THINKING_LEVEL=medium`, `VERTEX_MAX_OUTPUT_TOKENS=32768`, temperature 1.0 (as Run B) |
| Start | **Gemini writes round 0** from the photos. cadrille's RealCAD programs are only on Metom's machine; cadrille scores 12.75 % aligned IoU on these photos and works in its own canonical frame, which would need PR #15's orientation search. |
| Rounds | 6; `--patience 0` (required by `--mask-fit`; patience did not help in Run B) |
| Method flags (all arms) | `--mask-fit --bbox-from masks --gate-signal mask --depth-align scale_shift --no-weights`: start from the silhouettes' visual hull; fit every program (per-axis scale and move) to the SAM silhouettes before it is checked; keep an edit only if the silhouettes improve; show the agent depth only up to a per-view scale and shift, with metric-depth view weights off (VGGT depth has no metric scale). This follows Metom's PR #17 ("remove every use of absolute depth"); fixed here from first principles, not tuned on evaluation parts. |
| Arms (one `refine.py` call per part, so they **share round 0**) | `geo` (ours): residual images and table, measured gate. `premise` (baseline): the same loop, but the agent sees no residuals and a VLM judge (target vs the two programs' renders) decides keep or revert. Optional `vlm` (`run_realcad.sh imgvlm`, own round 0): CADCodeVerify-style, with verification questions written once from the target photos and filtered by answering them on the target. |

Fairness: both arms get the same mask fit and the same placement. The only differences are what the agent sees and who decides.

## 4. Fixes made before any run (each with a test)

1. **`mask_fit.py` was biased.**
   - **Problem:** target masks were box-filtered down to 128 px but the candidate was rasterised straight at 128 px. On a 40×20×10 plate the true placement scored below a wrong one (0.973 vs 0.980), and the fit made the plate 5 % too thick. With the bias removed, the scale-and-centre simplex stalled at 13 % too thick. The existing test failed on macOS.
   - **Fix:** render the candidate at 2× and box-filter it the same way, and search the 6 faces of the bounding box with restarts. The plate now comes out 0.989 (z scale), at 17 s per fit instead of 5 s.
   - Tuned only on the synthetic test box.
2. **An empty visual hull killed the whole lane.** `--bbox-from masks` computed the hull outside the part's `try`, and the hull is empty on 14 img parts. Now the hull falls back to the depth box (logged in `internal/bbox.json`), and one view never counts as a hull. A part with no usable box, or whose first program never builds, writes `internal/skipped.json` and counts as a failure (IoU 0, invalid output), not as missing.
3. **Metric-depth view weights broke on uncalibrated VGGT depth.** `view_weights.py` uses synthetic metric-depth tolerances (`DEPTH_TOL = 0.03`), giving all-zero weights on 26/50 `img` parts (which also dropped `detail_strip`), `< 0.5` on 40/50 parts (disabling `geo_accept`'s per-view drop guard), and single-view weights on 5 parts. `--no-weights` switches them off for RealCAD, and `mask_fit` / `detail_strip` fall back cleanly to uniform weights when all weights are zero.
4. **Costs and multi-lane monitoring.** The shared round-0 call and verification-question calls were in no arm's cost. `internal/usage.json` and `questions.json` now record them, and both `realcad_eval.py` and `check_runs.py` add them. `check_runs.py` also tracks active parts per lane (`_partN`) rather than flagging parallel lanes as crashes, and preserves all RealCAD CLI flags on reruns.

The full suite passes, except the 4 `test_illegal_shapes.py` cases that also fail on main.

## 5. Metrics (`realcad_eval.py`)

Every program at three stages:
- `init`: Gemini one-shot;
- `round0`: after the round-0 mask fit, where the loop starts;
- `final`.

| protocol | what | why |
|---|---|---|
| **aln (primary)** | 3D IoU after a similarity (rotation, translation, one scale), fitted by symmetric ICP from 72 starts (the 24 axis-aligned rotations × turns of 0/30/60°), best by Chamfer, starting from the prediction as produced | Photos fix no frame or size, and the img registration is often far off (§2). Shape only, applied the same way to every method and to external predictions. |
| reg | 3D IoU in the target frame (final_eval.py's numbers) | For img this also contains VGGT's camera error through the camera-only GT registration. |
| cad | cadrille's RealCAD protocol (unit cube, best of 24 rotations by Chamfer, 8192 points) on the prediction as produced | Same protocol as cadrille's 12.75 % on test50. It searches no in-plane turn, so it penalises img programs for the VGGT frame's turn about the table normal; compare with cadrille under aln (`--external`). |
| orc | OpenRealCAD's Chamfer (DeepCAD `evaluate_ae_cd.py`: GT ×0.75/max\|bbox\| about the origin, 2000 points, squared, no multiplier, median) and IR | For the published comparison. Its noise floor (GT against itself) is ~6e-4. |

**IoU rule (a):** an open solid, or a part with no program, scores IoU 0, as `final_eval.py` does. Cost per part includes the shared calls. (Sensitivity analysis for meshes that are open only in how they are stored: Deviation 7.)

## 6. Hypotheses and tests (paired over the 48 evaluation parts)

- **Primary** (Holm-corrected together, α = 0.05; Wilcoxon signed-rank, bootstrap 95 % CI of the mean Δ, W/T/L with ties at |Δ| ≤ 0.005):
  - **H1:** img, `geo` final > `geo` round0 (the loop's gain on real photos).
  - **H2:** img, `geo` final > `premise` final (measured gate vs VLM judge).
- **Secondary** (no correction, reported as such):
  - **H3:** cam `geo` final > img `geo` final (the cost of estimated cameras and depth).
  - `geo` final vs `init` (Gemini one-shot).
  - `premise` final vs round0.
  - The cam loop gain.
  - If the 2×2 is run: cam `geo` vs cam `premise`.
  - If run: img `geo` vs `vlm` (own round 0, so not paired by start).
- **Strata**, all defined without the GT:
  - VGGT flag;
  - start box from the hull vs the depth fallback (an empty hull means inconsistent measurements);
  - VGGT cameras at least 25° apart or not;
  - the `gt95` subset.
  - Analysis only (uses the GT-fit cameras): camera class good / aliased / wrong.
- **Secondary, GT-free abstain policy:** refine only when certificate v1 holds (VGGT flag `ok` and a non-empty hull), otherwise fall back to `round0` or `init` (before any camera-dependent silhouette fit). The same with certificate v2 (v1 and cameras at least 25° apart). This tests whether a system that detects bad measurements does better.
- **Sensitivity:** the same tables without the 3 `check` parts.
- One seed. The seed-noise floor from Run A/B (`abl_main` vs `abl_main_s1`) is pending from Teo; differences below it are not findings.

## 7. Published numbers: what is and isn't comparable

- **OpenRealCAD Table 3** (real-domain test: DeepCAD* 0.293 / 15.38 %, Img2CAD† 0.302 / 30.77 %, CADCrafter† 0.309 / 17.09 %, RealCAD 0.308 / 48.72 %; mCD / IR).
  - **Same:** dataset and Chamfer convention.
  - **Different parts:** their 30 % test split isn't released, and we use test50.
  - **Trained on these photos:** all their methods were trained on DeepCAD renders plus the other 70 % of these real photos. Ours uses none.
  - **Different frame:** their models predict in the canonical frame without alignment. The closest like-for-like comparison is our cam-setting `orc mCD reg` (canonical frame from the oracle cameras), with img `orc mCD aln` stated as aligned.
  - **No IoU:** they report none, so our IoU has no published counterpart.
  - **Claim:** an indicative comparison only, never "beats".
- **cadrille** on the same photos: 12.75 % (`cad`, `cadrille/results/realcad_test50.md`, Metom's run). Same protocol and parts as our `cad` column.

## 8. Runs, budget, time

| step | what | cost (est.) | time (est.) |
|---|---|---|---|
| pilot | `bash run_realcad.sh pilot`: 2 dev parts × {img, cam} × {geo, premise} | ~$4 | ~1 h |
| main | `bash run_realcad.sh main`: img {geo, premise} + cam {geo}, 48 parts, 4 + 2 lanes | ~$65–75 (geo ~$0.40/part as in Run B; premise ~$0.5–0.8/part: edit + judge each round) | ~6–8 h |
| preferred | `full` instead of `main` (adds cam premise, the 2×2, sharing cam's round 0) | +~$22–25 | +~2 h |
| optional | `imgvlm`: CADCodeVerify-style arm on img | ~$40–50 | ~4 h |

- **Pilot gates the main run.** The pilot must finish both settings without crashes, with every stage scored by `realcad_eval.py --glob 'runs/*_rcpilot_*' --parts data/realcad/test50_dev.txt`. Its measured $/part sets the real budget. **Stop and re-plan** if premise is above $1.2/part or geo above $0.8/part.
- **Watch with** `check_runs.py --glob 'runs/*_rc_*' --parts data/realcad/test50_eval.txt --watch 600 --budget <cap>`.
- **Keep the Mac awake:** charger in, lid open. refine.py pauses for up to 12 h when the display is off.

## 9. Threats to validity

- **One seed, 48 parts.** Real-photo parts vary a lot, so the paired design and the shared round 0 matter.
- **VGGT failures dominate img.** That is a finding about the inputs, not the loop, and the strata separate the two.
- **Alignment.** aln forgives frame and size for everyone, so a blob can align well. reg and cad are reported next to it, and the claim rests on paired differences, not absolute values.
- **Hidden geometry.** The gate uses silhouettes only (`--gate-signal mask`), so edits that change only hidden geometry are invisible to it (the Run B 30435 lesson). The agent still sees relative depth.
- **Oracle leaks.** GT-fit cameras carry the CAD axes, centre and size. The cam setting is an upper bound, not a deployable result.
- **VLM judge implementation.** The `premise` judge and the optional `vlm` arm are CADCodeVerify-*style* in our harness (same model, start, images and placement), not their released code.
- **Batch priors in the VGGT conversion.** On degenerate parts (single view, or no usable turn axis), `data/convert_realcad_vggt.py` sets the camera elevation to the median of the `ok` parts in test50 (~44°), and `data/fit_realcad_pose.py`'s weak priors were set on test50's masks. Neither uses the GT.
- **Code changes before evaluation.** The mask-fit change (§4) alters the method relative to Metom's two-part results. It was validated on synthetic boxes only.

## Deviations

**2026-11-29, before any evaluation run** (only free `--backend echo` smoke runs had been made). Found by an external review (Gemini) and checked here; each change has a test.

1. **Baseline arm `vlm` → `premise`** (H2 and the secondary comparisons; `run_realcad.sh` modes `pilot`/`main`/`full`, new `campremise`, optional `imgvlm`). Reasons: it is the same baseline as the synthetic E1 run, so the two results can be read together; it costs about half (no questions, no answers); the hypothesis (measured gate vs VLM judge) is unchanged. The CADCodeVerify-style arm stays available as an optional run.
2. **Scorer: frame-free protocols start from the prediction as produced.** Before, `aln` and `cad` started from the program mapped through the camera-only registration. On 3 eval parts (`00026341`, `00037960`, `00084665`) that registration has a negative scale (VGGT's cameras fit the GT-fit ones only mirrored), which turned every program inside out: IoU 0 under aln and cad for any prediction, even the GT. It also made `aln` depend on the GT-fit cameras. Now `reg` is left out (with a note) when the registration's scale is ≤ 0, and `aln` uses 72 ICP starts instead of 24 (a random turn about z had left one part at 0.877 IoU against itself; now 0.954; min over 96 random turns of the 48 GTs 0.935).
3. **Oracle frame and views.** 17 of 50 `test50_gt` targets had the table under −Z, ±X or ±Y while the prompts say "Z is up" and the camera text put cameras below the XY plane. The cam targets are now turned (a quarter or half turn, `frame_rotation`) so the table normal is +Z; `to_cad` undoes it. And 2 parts (`00101787`, `00103629`) had 4 views in cam (colour-mask stand-ins) but 2 and 1 in img; cam now uses the same views as img, so the settings differ only in cameras and depth.
4. **Camera analysis corrected; certificate v2 added.** The earlier "34 → 17 of 50 wrong once symmetry is allowed for" counted aliased cameras as fine. They are not: VGGT stacked look-alike views on one side. The symmetry test also forgave small asymmetric features; it now needs both directions' mean distance < 0.015 and their 99th percentile < 0.04 (`eval_realcad_recon.symmetry_group`). New columns in `input_check` (camera class, smallest camera separation) and a GT-free certificate v2 as an extra stratum and abstain row. v1 stays as pre-registered.
5. **Depth display guard.** `--depth-align scale_shift` fitted gains down to 0.012 on echo candidates, so a nearly flat candidate "explained" the target's relief with near-zero depth error. A gain outside [0.25, 4] now falls back to the shift alone. This only changes what the agent is shown; the gate uses silhouettes.
6. **`--gate off` with a judge arm** (for the synthetic E1b) crashed, and would then have told the agent the geometric check's verdict and score. Fixed: every built edit is kept, no judge is asked, and an arm that sees no residuals is told nothing about the check. RealCAD runs never use `--gate off`.

**2026-11-29, 17:45, while the full run's last part was running, before its final scoring.** Found while checking interim scores. No repaired score had been computed when this was written.

7. **Sensitivity analysis for meshes with export defects; rule (a) stays primary.** 32 scored predictions (config × stage × part; some share a mesh, e.g. both arms' `init`) have a mesh that fails the watertight check, so rule (a) scores them 0, although each one's CAD solid is valid (it passes `generate_solid.check_solid`, every shell closed) and the mesh encloses that solid's volume to within 0.01 %. With GT cameras: `00011604`, `00014960`, `00016271`, `00017637` and `00045236` at every stage of both arms, and the `premise` final of `00052829`. Image-only: the `premise` final of `00014960` (counted on 47 of the 48 image-only parts; the report lists the final set). Two defects, both in how the mesh is stored, not in its shape:
   - 31 predictions: CadQuery's STL export (`generate_solid.py`) writes zero-area triangles at the poles of rounded corners. Once their vertices are merged, each leaves a zero-length edge with one face and an edge with four.
   - 1 prediction (`00052829`): the solid touches itself along an edge (a pocket floor meets the slanted back face exactly, so the rim has zero thickness there), so that edge has four faces.

   Rule (a) stays the primary analysis for every table and test. The sensitivity analysis is the same scorer with one change (`realcad_eval.py --repair`, written to `results/realcad/repaired/`):
   - **Qualifies:** a mesh that fails the watertight check, whose CAD solid (`solid.step`, written next to it) passes `check_solid` with every shell closed, and whose volume is within 0.1 % of that solid's.
   - **Repair** (no vertex moves, the surface is unchanged): drop the zero-area triangles. At an edge with four or more faces, pair the faces around the edge so each pair encloses the solid, keep one pair on the edge, and cut the other pairs' faces in two at the edge's midpoint, so each sheet has its own copy of the edge.
   - **Used only if** the result is watertight with positive volume, manifold3d (the boolean engine behind IoU) accepts it, and its volume is within 0.5 % of the CAD solid's; otherwise the prediction keeps its 0. The manifold3d check is explicit because trimesh's boolean does not check it, and a rejected mesh gives an empty intersection, i.e. IoU 0.
   - Every other prediction keeps its primary score. The rule is the same for every method, stage and setting, and the report lists every prediction it changed.
   - **Expected direction, stated before scoring:** H1 cannot change (no image-only `geo` mesh qualifies), and in H2 only the judge's score can rise. With GT cameras, the 5 parts stop being ties at 0 in the loop-gain and gate-vs-judge comparisons, the judge's `00052829` final stops being 0, and H3 stops counting the 5 parts as losses for GT cameras.
   - **Not changed:** the loop and `generate_solid.py`, so every run stays comparable. The repair was chosen on geometric checks alone: on these meshes it keeps the area exactly and the volume to 1e-12, and each result is watertight and accepted by manifold3d.

**2026-11-30, after the pre-registered results were final.**

8. **Exploratory follow-up: the gate with aligned depth, view weights and a hand-over** (`results/realcad_followup/`). Not part of the pre-registered tests; reported as exploratory. Motivated by the pre-registered results: the silhouette-only gate was 69% accurate even with GT poses, and lost to the judge on parts whose views disagree. Code `audit-fixes` `69d835e4`; same round-0 programs as the original runs, so comparisons are paired by start.
   - **GT poses (48 parts):** the original `rc_cam` flags minus `--gate-signal mask`, so the gate scores silhouettes and aligned depth. Gate accuracy on its own edits 77% (old 69%); final IoU 0.677 vs 0.697 under rule (a) (two valid solids exported open STLs), 0.802 vs 0.781 repaired; neither difference significant.
   - **Estimated poses:** `--weight-tol 0.06 --handover judge` and weights on. The tolerance was set on dev part 7186 and checked against the eval parts' depth error, so it is not independent of the evaluation set. 18 of 48 parts have a trusted view and were run with the new gate; the other 30 hand over to the judge, which is exactly the existing `rc_img/premise` run. Combined: 0.607 (one-shot 0.592, judge 0.580, old ours 0.545); vs old ours +0.062 [+0.013, +0.114], vs judge +0.027 [−0.005, +0.067].
   - **Replays** of the gate on recorded edits (no new model calls) isolate depth: on the judge loop's 168 decisive GT-pose edits, silhouette-only 69%, silhouette + depth 81%, judge 64%.
   - The rule (a) primary analysis is unchanged; repaired scores are the sensitivity analysis of Deviation 7.
