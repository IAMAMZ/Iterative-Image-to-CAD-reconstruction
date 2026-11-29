# RealCAD real-photo runs: plan (pre-registered)

Written 2026-11-28, before any evaluation run. Changes after this commit go in **Deviations** at the end, with the reason. Branch `realcad-runs` = main + PR #16 (renderer retry) + PR #17 (Metom's GT-free options) + the fixes and tools below.

## 1. Questions

On real photos, where the masks, cameras and depth are estimated:

1. **Q1. Does the loop still help?** The loop is: agent edits, measured silhouette check keeps or reverts. Compare its final program with Gemini's one-shot program.
2. **Q2. Does the measured gate beat a VLM judge?** The judge is the published CADCodeVerify-style review. This is the project's central claim, now under measurement noise.
3. **Q3. How much do the estimated cameras and depth cost?** Compare with the same method given GT-fit cameras and depth, and find where the loss comes from.
4. **Context only:** where these numbers sit next to published results on the same dataset.

## 2. Data

**Dataset.** Our RealCAD data is **OpenRealCAD** (Sun et al. 2026, arXiv 2608.30617; code github.com/sunyh39/RealCAD; data ModelScope `yeguomao/RealCAD`).
- It has 392 DeepCAD models, 3D-printed, each with 4 photos from a fixed camera while the part is turned on a table. Our `data/realcad/all_ids.txt` has the same 392 ids.
- It is **not** CADCrafter's 150-part "RealCAD" set (CVPR 2025), which is not public.

**Parts.** `test50` = the first 50 parts of our seeded test split (`data/realcad/split_meta.json`).
- **Dev:** `00000797` and `00007186` (`data/realcad/test50_dev.txt`). PR #17 was developed on these two, so they are used only for the pilot and left out of every reported number.
- **Evaluation:** the other **48** (`data/realcad/test50_eval.txt`).

**Settings.** Both use the same 4 photos and the same SAM 3 masks (hole-kept).

| setting | targets | cameras | depth | uses GT? |
|---|---|---|---|---|
| **img** (the real result) | `realcad_test50` | VGGT, from the photos | VGGT | no (`uses_ground_truth: false`) |
| **cam** (upper bound) | `realcad_test50_gt` | GT CAD mesh fitted to the masks | GT mesh, inside the mask | yes |

Build the targets with `uv run python data/realcad_targets.py --split data/realcad/test50` and the same with `--split data/realcad/test50_gt`.

**Measurement quality**, measured 2026-11-28 before any run (`uv run python data/realcad_input_check.py` writes `results/realcad/input_check.{md,csv}`):
- **VGGT's own photo-only self-check:** `ok` 27, `inconsistent_views` 18, `symmetric_or_single_view` 5.
- **VGGT camera vs GT-fit camera of the same photo**, worst view per part:
  - median 100°; **34 of 50 parts have a view off by more than 30°**;
  - by flag (medians): `ok` 10°, `inconsistent_views` 121°, `symmetric_or_single_view` 156°.
- **Empty visual hull** (cameras and masks contradict each other, so no solid can explain them): **14 of 50** img parts. That is 12 of the 18 `inconsistent_views` parts and 2 of the 27 `ok` parts, one of them dev `00000797`. 0 of 50 cam parts. So the GT-free hull test and VGGT's self-check largely agree.
- **Views:** 48 parts have 4 views, `00101787` has 2 and `00103629` has 1 (the other SAM masks were empty).
- **GT:** watertight for all 50 parts in both frames. In `test50_gt`, 3 parts are flagged `check`, meaning the CAD outline runs past the print: `00106978`, `00088279`, `00026341`.

So in the img setting, camera estimation fails outright on about a third to a half of the parts. The analysis is built around this (§5, §6).

## 3. Method and baselines

| | |
|---|---|
| Model | `gemini-3.8-flash` on Vertex, `VERTEX_THINKING_LEVEL=medium`, `VERTEX_MAX_OUTPUT_TOKENS=32768`, temperature 1.0 (as Run B) |
| Start | **Gemini writes round 0** from the photos. cadrille's RealCAD programs are only on Metom's machine; cadrille scores 12.75 % aligned IoU on these photos and works in its own canonical frame, which would need PR #15's orientation search. |
| Rounds | 6; `--patience 0` (required by `--mask-fit`; patience did not help in Run B) |
| Method flags (all arms) | `--mask-fit --bbox-from masks --gate-signal mask --depth-align scale_shift`: start from the silhouettes' visual hull; fit every program (per-axis scale and move) to the SAM silhouettes before it is checked; keep an edit only if the silhouettes improve; show the agent depth only up to a per-view scale and shift (VGGT depth has no metric scale). This follows Metom's PR #17 ("remove every use of absolute depth"); fixed here from first principles, not tuned on evaluation parts. |
| Arms (one `refine.py` call per part, so they **share round 0**) | `geo` (ours): residual images and table, measured gate. `vlm`: CADCodeVerify-style. Verification questions are written once from the target photos and filtered by answering them on the target. Each round the agent sees the failed questions, and a VLM judge decides keep or revert. |

Fairness: both arms get the same mask fit and the same placement. The only differences are what the agent sees and who decides.

## 4. Fixes made before any run (each with a test)

1. **`mask_fit.py` was biased.**
   - **Problem:** target masks were box-filtered down to 128 px but the candidate was rasterised straight at 128 px. On a 40×20×10 plate the true placement scored below a wrong one (0.973 vs 0.980), and the fit made the plate 5 % too thick. With the bias removed, the scale-and-centre simplex stalled at 13 % too thick. The existing test failed on macOS.
   - **Fix:** render the candidate at 2× and box-filter it the same way, and search the 6 faces of the bounding box with restarts. The plate now comes out 0.989 (z scale), at 17 s per fit instead of 5 s.
   - Tuned only on the synthetic test box.
2. **An empty visual hull killed the whole lane.** `--bbox-from masks` computed the hull outside the part's `try`, and the hull is empty on 14 img parts. Now the hull falls back to the depth box (logged in `internal/bbox.json`), and one view never counts as a hull. A part with no usable box, or whose first program never builds, writes `internal/skipped.json` and counts as a failure (IoU 0, invalid output), not as missing.
3. **All-zero view weights gave NaN fit scores.** This happens when every view distrusts the others, as with VGGT cameras that contradict each other. The fit now uses a plain mean, as the gate already does.
4. **Costs were under-counted.** The shared round-0 call and the verification-question calls were in no arm's cost. `internal/usage.json` now records them, and the scorer adds them: round 0 to every arm, the questions to `vlm`.

The full suite passes, except the 4 `test_illegal_shapes.py` cases that also fail on main.

## 5. Metrics (`realcad_eval.py`)

Every program at three stages:
- `init`: Gemini one-shot;
- `round0`: after the round-0 mask fit, where the loop starts;
- `final`.

| protocol | what | why |
|---|---|---|
| **aln (primary)** | 3D IoU after a similarity (rotation, translation, one scale), fitted by symmetric ICP from the 24 axis-aligned starts, best by Chamfer | Photos fix no frame or size, and the img registration is often far off (§2). Shape only, applied the same way to every method. |
| reg | 3D IoU in the target frame (final_eval.py's numbers) | For img this also contains VGGT's camera error through the camera-only GT registration. |
| cad | cadrille's RealCAD protocol (unit cube, best of 24 rotations by Chamfer, 8192 points) | Same protocol as cadrille's 12.75 % on test50. |
| orc | OpenRealCAD's Chamfer (DeepCAD `evaluate_ae_cd.py`: GT ×0.75/max\|bbox\| about the origin, 2000 points, squared, no multiplier, median) and IR | For the published comparison. Its noise floor (GT against itself) is ~6e-4. |

**IoU rule (a):** an open solid, or a part with no program, scores IoU 0, as `final_eval.py` does. Cost per part includes the shared calls.

## 6. Hypotheses and tests (paired over the 48 evaluation parts)

- **Primary** (Holm-corrected together, α = 0.05; Wilcoxon signed-rank, bootstrap 95 % CI of the mean Δ, W/T/L with ties at |Δ| ≤ 0.005):
  - **H1:** img, `geo` final > `geo` round0 (the loop's gain on real photos).
  - **H2:** img, `geo` final > `vlm` final (measured gate vs VLM judge).
- **Secondary** (no correction, reported as such):
  - **H3:** cam `geo` final > img `geo` final (the cost of estimated cameras and depth).
  - `geo` final vs `init` (Gemini one-shot).
  - `vlm` final vs round0.
  - The cam loop gain.
  - If the 2×2 is run: cam `geo` vs cam `vlm`.
- **Strata**, all defined without the GT:
  - VGGT flag;
  - start box from the hull vs the depth fallback (an empty hull means inconsistent measurements);
  - the `gt95` subset.
- **Secondary, GT-free abstain policy:** refine only when the VGGT flag is `ok` and the hull is non-empty, otherwise keep round 0. This tests whether a system that detects bad measurements does better.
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
| pilot | `bash run_realcad.sh pilot`: 2 dev parts × {img, cam} × {geo, vlm} | ~$5 | ~1 h |
| main | `bash run_realcad.sh main`: img {geo, vlm} + cam {geo}, 48 parts, 8 + 4 lanes | ~$80 (geo $0.40/part as in Run B; vlm ~$0.8–1.1/part, ~3 calls a round: answer, edit, judge) | ~5–6 h |
| optional | `full` instead of `main` (adds cam vlm, the 2×2) | +~$45 | +~2 h on 4 more lanes |

- **Pilot gates the main run.** The pilot must finish both settings without crashes, with every stage scored by `realcad_eval.py --glob 'runs/*_rcpilot_*' --parts data/realcad/test50_dev.txt`. Its measured $/part sets the real budget. **Stop and re-plan** if vlm is above $1.5/part or geo above $0.8/part.
- **Watch with** `check_runs.py --glob 'runs/*_rc_*' --parts data/realcad/test50_eval.txt --watch 600 --budget <cap>`.
- **Keep the Mac awake:** charger in, lid open. refine.py pauses for up to 12 h when the display is off.

## 9. Threats to validity

- **One seed, 48 parts.** Real-photo parts vary a lot, so the paired design and the shared round 0 matter.
- **VGGT failures dominate img.** That is a finding about the inputs, not the loop, and the strata separate the two.
- **Alignment.** aln forgives frame and size for everyone, so a blob can align well. reg and cad are reported next to it, and the claim rests on paired differences, not absolute values.
- **Hidden geometry.** The gate uses silhouettes only (`--gate-signal mask`), so edits that change only hidden geometry are invisible to it (the Run B 30435 lesson). The agent still sees relative depth.
- **Oracle leaks.** GT-fit cameras carry the CAD axes, centre and size. The cam setting is an upper bound, not a deployable result.
- **VLM judge implementation.** Our `vlm` arm is CADCodeVerify-*style* in our harness (same model, start, images and placement), not their released code.
- **Code changes before evaluation.** The mask-fit change (§4) alters the method relative to Metom's two-part results. It was validated on synthetic boxes only.

## 10. For the reviewer (Carbon)

Please check:
1. `mask_fit.fit`: the face parameterisation, the bounds and penalty, the never-worse guard, and the supersampled comparison.
2. `refine.start_bbox` and the moved per-part `try`. Is any part now silently skipped that used to run?
3. `realcad_eval.to_cad` is the exact inverse of `realcad_targets.build_target`. The tests check that gt.stl maps back onto the CAD mesh.
4. `align`: the symmetric ICP, the scale, the 24 starts, and whether it can inflate IoU.
5. Is the OpenRealCAD convention right against DeepCAD's `evaluate_ae_cd.py`? Also its out-of-bound rescale.
6. Cost attribution (`stage_cost`, `usage.json`).
7. **The design:** dev/eval split, the primary endpoints, the Holm family, the strata defined without GT, and whether a fairer published comparison exists.

## Deviations

(none yet)
