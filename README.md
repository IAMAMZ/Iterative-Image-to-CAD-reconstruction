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

## Run the loop on real parts (fake agent, still no API keys)

The data is in private Hugging Face datasets of the CSC2529 org, so log in once with a member's token.

```sh
uv run hf auth login
uv run python data/download.py --only fusion360 --only cadrille
uv run python data/fusion360_targets.py --split data/fusion360/tuning.txt --out data/generated/targets/demo --limit 2
uv run python cadrille_init.py convert --tag rl --targets data/generated/targets/demo --out data/generated/init/demo
uv run python refine.py data/generated/targets/demo/* --init data/generated/init/demo \
    --arm main --rounds 2 --backend echo --name demo
```

Open `runs/<date>_demo/README.md`. For the real agent, drop `--backend echo` and set up Gemini:
`cp .env.example .env`, fill in `GOOGLE_CLOUD_PROJECT` and `VERTEX_MODEL`, then
`gcloud auth application-default login`.

## More

- [USAGE.md](USAGE.md): every script, the arms and ablation flags, the RealCAD process and results.
- `uv run python data/download.py` fetches all data (Fusion 360, DeepCAD, RealCAD, cadrille outputs).
  After changing files under those folders, upload them with `hf upload` and bump the pinned
  revision in `data/download.py`.
