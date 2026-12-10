# Usage reference

Everything beyond the quick start in [README.md](README.md).

## Layout

- **root**: the pipeline (`refine.py`, `generate_solid.py`, `compare.py`, `vlm.py`, ...) and the
  evaluation scripts (`final_eval.py`, `realcad_eval.py`, `summarize_runs.py`, `report.py`, ...).
  They import each other by name, so they stay side by side.
- `data/`: dataset builders and experiments (`data/README.md`); the datasets themselves are
  downloaded into `data/deepcad/`, `data/fusion360/`, `data/realcad/` by `data/download.py`.
  `data/notebooks/` holds the Kaggle / Colab GPU notebooks (SAM 3 masks, VGGT, MapAnything).
- `results/`: frozen write-ups, each with the scripts that made its numbers.
- `cadrille/`: the vendored cadrille model and our scripts that run and score it (`cadrille/UPSTREAM.md`).
- `tests/`: `uv run pytest` (fixtures in `tests/fixtures/`, so no download is needed).
- `examples/`: a sample part for the quick start.
- `run_b.sh`, `run_realcad.sh`: batch runners for the ablation and the RealCAD runs.

## Scripts

- `examples/flange.py` — a 3D part written as CadQuery code (just the shape, nothing else).
- `generate_solid.py` — runs a part file, checks the part is OK, saves it, and takes its pictures.
- `op_checker.py` — watches every CadQuery command as it runs and logs the illegal ones (with the line and a hint how to fix it).
- `cq_render.py` — the camera: turns a 3D shape into pictures.
- `rig.py` — decides where the 4 cameras stand (RealCAD-style table views: 45° up, 90° apart); saves them in `rig.json`.
- `compare.py` — scores a guess against the real 3D part: how well outlines overlap (IoU) and how far off the depth is, per camera.
- `compare_image.py` — scores a guess against just a picture of the part (no 3D model): finds the camera angle, then compares outlines.

## Run

```sh
uv run python generate_solid.py examples/flange.py
```

Pictures and files appear in `runs/_scratch/flange/` (`renders/` = pictures, `internal/` =
machine-readable data; see `layout.py`).

Every command is checked by the CAD kernel and written to `runs/_scratch/flange/internal/ops_log.jsonl`.
If a command is illegal the run stops, exits with code 1, and prints e.g.

```
[ERROR  ] step  6 (line 3) fillet(20): StdFail_NotDone: BRep_API: command not done
          hint: the fillet/chamfer is too big for the selected edges ...
```

## Test

```sh
uv run pytest tests -v -s
```

- `tests/test_illegal_shapes.py` — sends illegal commands and checks each is caught, at the right step, with a hint.
- `tests/test_fusion360_pipeline.py` — Fusion360 targets, cadrille programs, placement, 3D scores.
- `tests/test_view_weights_and_geo_check.py` — corrupted views get down-weighted; the weighted acceptance rule.
- `tests/test_vlm_parsing.py` — parsing of agent replies, question/answer prompts, program formatting.
- `tests/test_sandbox.py` — the sandbox blocks files, network and writes; builds are unchanged (Linux only).
- `tests/test_refine_echo.py` — the whole refinement loop, every arm, with a fake agent (no model).
- `tests/test_compare.py` — checks the scores and colours of the checker are right.
- `tests/test_compare_image.py` — checks the picture checker finds the right angle and scores wrong parts lower.
- `tests/test_feedback.py` — edit feedback (attempt log, history, repeat guard, effect image) never leaks the ground truth.
- `tests/test_patience.py` — `--patience K`: tentative branches are judged against the last committed state and rolled back.
- `tests/test_mask_fit.py` — `--mask-fit` finds a known scale and move, and the block it writes builds.
- `tests/test_init_retry.py` — a starting program that fails to build is retried once.
- `tests/test_eval3d_robust.py` — 3D scores on awkward but valid solids (analytic expected values).
- `tests/test_repeats.py` — the repeat-rate metric.
- `tests/test_realcad_eval.py` — RealCAD protocols, frame maps, alignment, and reading run folders.
- `tests/test_judge_vs_gate.py` — judge and gate decisions against the true label.
- `tests/test_vertex_ai.py` — the Vertex AI backend with Gemini stubbed out.
- `tests/test_budget_guard.py`, `tests/test_check_runs.py` — the run watchdog and its rerun commands.

## Make your own part

Copy `examples/flange.py`, change the shape, and keep the last line as `result = ...`.

## Compare a guess to the real part

```sh
uv run python generate_solid.py real.py  --out runs/_scratch/real
uv run python generate_solid.py guess.py --out runs/_scratch/guess --like runs/_scratch/real   # same size frame!
uv run python compare.py runs/_scratch/real runs/_scratch/guess
```

Look at `runs/_scratch/guess/diff/summary.png`: red = material the guess is missing,
blue = extra material, the heatmap = how wrong the depth is (pale = right, dark = wrong).

## Compare a guess to just a picture

At test time there is no 3D model, only an image. This finds the camera angle
that best fits, lines the outlines up, and scores how well they match.

```sh
uv run python generate_solid.py guess.py --out runs/_scratch/guess
uv run python compare_image.py photo.png runs/_scratch/guess                  # camera unknown: search
uv run python compare_image.py photo.png runs/_scratch/guess --camera top_right  # camera known
```

Look at `runs/_scratch/guess/compare_image/summary.png`: the picture, the guess from the found
angle, and the overlay (red = missing, blue = extra). Size can't be judged from one
picture, so only the shape counts.

## Refinement loop (Stage 1)

Data: 345 Fusion360 test parts. Their ground-truth meshes and cadrille's predicted CadQuery
programs come from `uv run python data/download.py --only fusion360 --only cadrille`
(`cadrille/results/fusion360_test_gt/`, `cadrille/work_dirs/f360_rl_test/`).
Stage 1 uses a stratified subset of 60 parts (cadrille-IoU bin x mesh complexity).

The agent runs on Gemini through Vertex AI by default: `cp .env.example .env`, set
`GOOGLE_CLOUD_PROJECT` and `VERTEX_MODEL`, and authenticate once with
`gcloud auth application-default login`. `--backend ollama` switches back to the local model.

```sh
uv run python cadrille_init.py split                # -> data/fusion360/stage1.txt (+ stage1_meta.json)
uv run python data/fusion360_targets.py             # -> data/generated/targets/fusion360/<part>/
uv run python cadrille_init.py convert --tag rl     # -> data/generated/init/cadrille_rl/<part>.py
uv run python refine.py data/generated/targets/fusion360/* \
    --init data/generated/init/cadrille_rl --arm main --rounds 4 --name stage1
```

The run goes to `runs/<date>_stage1/`. **Open its `README.md`**: it has the headline table,
where to look and what every file is, and is kept up to date while the run is going.
`results.md` has every part (worst starting program first) and a small IoU-by-round chart per
part; `parts/<part>/progress.png` shows each arm's program after every round (green = kept,
red = rejected) next to the target, and `compare.png` the final programs in four views; `parts/<part>/scores.md` lists every round
(what the model changed, kept or not, 3D IoU before → after). Round folders are named by
outcome (`round_02_kept`, `round_03_rejected`, ...) and `<arm>/final` links to the one the arm
ended with. `uv run python report.py runs/<run>` rebuilds the pages.

**Tuning set.** Pilots and prompt changes run on 9 other test parts (same strata, none of the
60 evaluation parts), so the evaluation parts stay unseen until the final run:

```sh
uv run python cadrille_init.py tune                 # -> data/fusion360/tuning.txt (+ tuning_meta.json)
uv run python data/fusion360_targets.py --split data/fusion360/tuning.txt --out data/generated/targets/fusion360_tuning
uv run python cadrille_init.py convert --tag rl --targets data/generated/targets/fusion360_tuning --out data/generated/init/cadrille_rl_tuning
```

Dry run without any model: `--backend echo` (a fake agent that perturbs one number per round).

**Sandbox (Linux, opt-in).** `--sandbox` (on `refine.py` and `cadrille_init.py convert`) builds
every model-written program inside bubblewrap (`bwrap`): no network, home directory and data
hidden, only the candidate's output folder writable. Off by default so macOS/Windows work as before.

**Frame.** cadrille writes programs in a canonical frame with the longest side about 200; the
ground truth is mapped into the same frame, so lengths are "units", not mm.

**Round 0** is cadrille's program. Its scale is first fitted to the target's silhouettes and depth
maps (`cadrille_init.py`, a GATOR-style placement step, GT-free; `--no-placement` to ablate).

**Arms** (`--arm main` = premise,vlm,geo,hybrid; `--arm all` adds the two analysis arms). Every
arm also gets the **CAD-kernel report** (per-operation warnings such as no-op cuts or a part that
fell apart, from `op_checker.py`), and build errors go back to the agent for repair.

| arm | agent sees | edit kept if |
|---|---|---|
| `premise` | target + candidate renders | VLM judge (`KEEP A/B`) |
| `vlm` | + failed verification questions (CADCodeVerify-style) | VLM judge |
| `geo` | + silhouette/depth residuals, zoom on largest residual, per-view table with view weights | weighted forward-rendering check |
| `hybrid` | everything above | check passes **and** judge agrees (judge alone if the check is inconclusive) |
| `oracle` | as geo | hidden 3D IoU rises (upper bound, analysis only) |
| `gsolver` | as vlm + GT property table | always (CADCodeVerify's geometric-solver* upper bound) |

**View weights** (`view_weights.py`): each target view's depth is back-projected and checked
against all other views (space carving); views that disagree with the rest get a low weight, count
less in the score and cannot veto an edit. Clean renders give weight 1 for every view.

**Stopping:** `--rounds`, `--budget-seconds`, the agent replying `NO_CHANGE`, or every
verification question answered "Yes".

**Ablations:** `--no-weights`, `--no-kernel`, `--no-residuals`, `--no-residual-images`,
`--no-detail`, `--no-images`, `--no-placement` (cadrille_init), `--init` omitted (agent starts from
scratch), `--shadow-judge` (judge every edit in every arm for agreement statistics),
`--geo-signal mask|depth` (check and evidence from the silhouette or the depth error only),
`--views worst` (one view, picked from the round-0 program), `--gate off` (keep every built
edit; the check is still logged), `--patience K` (geo/oracle: an edit that fails the check
stays as a tentative branch for up to K more rounds, is committed only if the branch beats
the last committed program, else rolled back; the final program is always committed). Results:
`results/ablation/README.md`.

**Edit feedback** (`--feedback none|text|image`, default `image`, chosen in the feedback
pilot on the tuning parts; `none` is the pre-feedback method):
the next prompt lists the edits not kept since the last kept one (CHANGE line, diff, why it
was rejected, per-view deltas), a one-line round history, and blocks exact repeats before
building them; `image` adds an edit-effect grid (green = fixed, red = broken pixels).

Files:
- `refine.py` — the loop, arms and logging (every edit logs the geometric check's decision, the
  judge's where it ran, and what it really did to the hidden shape).
- `sandbox.py` — optional bwrap sandbox for builds (`--sandbox`).
- `geo_check.py` — weighted score and acceptance rule. `view_weights.py` — view confidence.
- `vertex_ai.py` — Gemini on Vertex AI backend; reads `.env` (project, location, model).
- `vlm.py` — backends (`vertex`, `ollama`, `echo`), prompts, verification questions, reply parsing.
- `cadrille_init.py` — stratified split, cadrille programs -> starting programs, placement fit.
- `data/fusion360_targets.py` — targets from the GT meshes.
- `eval3d.py` — offline scores: 3D IoU, IoGT, Chamfer, Hausdorff, F1@1%, normal consistency, and
  cadrille-protocol IoU/CD (round 0 reproduces `cadrille/results/fusion360_test.md`).
- `summarize_runs.py`, `figures.py` — tables and plots; `report.py` — a run's README, results.md and
  per-part pages (called by refine.py); `progress.py` — the round-by-round figures. `layout.py` — where files live in a rendered-solid folder.

## Real photos (RealCAD / OpenRealCAD)

`run_realcad.sh` runs the loop on 48 real parts from the photos alone. Ground truth is used
only for scoring.

**Default process** (`bash run_realcad.sh main`; `pilot` runs the 2 dev parts):
- **Data.** The paper's VGGT depth with SAM 3 masks. The VGGT cameras are refined by
  cross-view mask + depth consistency (`data/pose_consistency.py`,
  `data/consistency_pose_split.py`). The split is `data/realcad/test50_pc`; its targets are
  `data/generated/targets/realcad_test50_pc`.
- **Round 0.** A Gemini 3.8 Flash one-shot from the photos, with no mask fit.
- **Loop.** 6 edit rounds. An edit is kept by the camera-free boxsil judge
  (`--camfree --judge boxsil`), which fits a free pose per view and checks depth-box
  proportions plus the outline.
- **Score.** `realcad_eval.py`, the paper's evaluator. Strict rule: an open mesh scores 0.
  Add `--repair` for the lossless export repair.

```sh
python data/realcad_targets.py --split data/realcad/test50_pc   # build the targets (free)
bash run_realcad.sh main                                        # 4 lanes, runs/*_rcbox_part*
python realcad_eval.py --glob 'runs/*_rcbox_*' --out results/rcbox
```

**Options** (off by default):
- `bash run_realcad.sh main --vggt v2` uses the re-run VGGT data (`test50_v2_pc`). To
  rebuild that split, pass `--vggt v2` to `data/pose_consistency.py` and
  `data/consistency_pose_split.py`.
- `python realcad_eval.py --cad` scores an open mesh's aligned IoU on its CAD solid
  (`solid.step`, OpenCASCADE booleans, `data/cad_iou.py`) instead of 0.

The paper's pre-registered runs are still available. They use the mask fit, the silhouette
gate and the VLM judge, with VGGT or GT-fit cameras:
`bash run_realcad.sh paper-main | paper-full | paper-pilot | campremise | imgvlm`.

**Results.** All rows are on the 48 eval parts with aligned IoU from the paper's evaluator,
and all start from the paper's one-shot programs. Details are in
`results/paperstart/README_paper_table.md`.

| Method | strict [95% CI] | repair | $/part |
|---|---|---|---|
| Flash one-shot | 0.592 [0.532, 0.649] | 0.592 | $0.11 |
| VLM judge | 0.580 [0.519, 0.641] | 0.595 | $0.51 |
| Paper gate (mask fit + silhouettes) | 0.545 [0.472, 0.615] | 0.545 | $0.63 |
| **Boxsil judge (default)** | **0.668 [0.602, 0.729]** | **0.700** | $0.47 |
