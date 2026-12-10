# Iterative Image-to-CAD Reconstruction

Turn pictures of a part into editable CadQuery code: start from a one-shot program, let a VLM
agent edit it round by round, and keep only the edits a forward-rendering check accepts.

## Try it (no data, no API keys)

Needs [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/IAMAMZ/Iterative-Image-to-CAD-reconstruction.git
cd Iterative-Image-to-CAD-reconstruction
uv sync
uv run python generate_solid.py examples/flange.py   # a part -> runs/_scratch/flange/renders/
uv run pytest                                         # ~4 min; includes the full loop with a fake agent
```

## Setup for real runs (once)

**Data.** It is in private Hugging Face datasets of the CSC2529 org. Log in with a member's token:

```sh
uv run hf auth login
```

**Gemini (Vertex AI).** You need a GCP project with the Vertex AI API enabled and the
[gcloud CLI](https://cloud.google.com/sdk/docs/install):

```sh
cp .env.example .env          # then set GOOGLE_CLOUD_PROJECT=<your project id> in .env
gcloud auth application-default login
```

The other values in `.env` (model, region, prices) can stay as they are.
To skip Gemini, add `--backend echo` to any `refine.py` command. A fake agent then makes the
edits: it is free and needs no `.env`, so it is a good way to check a setup.

## Synthetic run (Fusion 360)

The targets are renders of Fusion 360 parts. The starting programs are cadrille's.

```sh
uv run python data/download.py --only fusion360 --only cadrille
uv run python data/fusion360_targets.py --split data/fusion360/tuning.txt   # 9 parts -> data/generated/targets/fusion360/
uv run python cadrille_init.py convert                                      # -> data/generated/init/cadrille_rl/
uv run python refine.py data/generated/targets/fusion360/* \
    --init data/generated/init/cadrille_rl --arm geo --name f360
uv run python final_eval.py --glob 'runs/*_f360' --parts data/fusion360/tuning.txt --out runs/f360_eval
```

The run is in `runs/<date>_f360/`: open its `README.md`. The scores are in `runs/f360_eval/README.md`.
For the 60 Stage 1 parts, leave out `--split` (default: `data/fusion360/stage1.txt`) and use
`--parts data/fusion360/stage1.txt`. `--arm main` runs every review method; `geo` is the gated one.

## RealCAD run (real photos)

The targets are real photos with VGGT depth and SAM masks. No ground truth is used.
Gemini writes the starting program from the photos.

```sh
uv run python data/download.py --only realcad
uv run python data/realcad_targets.py --split data/realcad/test50_pc   # 50 parts -> data/generated/targets/realcad_test50_pc/
uv run python refine.py data/generated/targets/realcad_test50_pc/{00000797,00007186} \
    --arm geo --camfree --judge boxsil --bbox-from masks --no-weights --rounds 6 --name rc
uv run python realcad_eval.py --glob 'runs/*_rc' --parts data/realcad/test50_dev.txt --out runs/rc_eval
```

These are the 2 dev parts. `bash run_realcad.sh main` runs the 48 evaluation parts in the
background with the same settings, then prints the commands to follow progress and to score.

## More

- [USAGE.md](USAGE.md): every script, the arms and ablation flags, the RealCAD process and results.
- `uv run python data/download.py` fetches all data (Fusion 360, DeepCAD, RealCAD, cadrille outputs).
  After changing files under those folders, upload them with `hf upload` and bump the pinned
  revision in `data/download.py`.
