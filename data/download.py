"""Fetch the dataset inputs and cadrille outputs from Hugging Face.

    uv run python data/download.py                                   # everything, pinned revisions
    uv run python data/download.py --only fusion360 --only cadrille  # just what Fusion 360 runs need
    uv run python data/download.py --latest                          # newest upload instead of the pin

reads   hf://datasets/CSC2529/image-to-cad-data   -> data/deepcad/, data/fusion360/, data/realcad/
        hf://datasets/CSC2529/cadrille-outputs    -> cadrille/work_dirs/f360_rl_{dev,test}/,
                                                     cadrille/results/fusion360_test_gt/
Both are private: `hf auth login` with a CSC2529 member token. Files land at the paths the code
has always used, and huggingface_hub caches them, so re-running only fetches what changed.
"""
import argparse
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parent.parent

# Bump a revision after uploading new files to that repo, so every checkout of the code names the
# data it was run on.
REPOS = {
    "CSC2529/image-to-cad-data": "6a50b7f32927780754f728a5f5a37d2e4423b0ac",
    "CSC2529/cadrille-outputs": "462e9c7c70bb54aa91aaad2719ee6b35b0c6c2c9",
}
PARTS = {  # name -> (repo, paths inside it)
    "deepcad": ("CSC2529/image-to-cad-data", ["data/deepcad/*"]),
    "fusion360": ("CSC2529/image-to-cad-data", ["data/fusion360/*"]),
    "realcad": ("CSC2529/image-to-cad-data", ["data/realcad/*"]),
    "cadrille": ("CSC2529/cadrille-outputs", ["cadrille/work_dirs/*", "cadrille/results/fusion360_test_gt/*"]),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=PARTS, action="append", help="fetch just this part (repeatable)")
    ap.add_argument("--latest", action="store_true", help="newest upload (main) instead of the pinned revision")
    args = ap.parse_args()

    wanted = args.only or list(PARTS)
    for repo, revision in REPOS.items():
        names = [n for n in wanted if PARTS[n][0] == repo]
        if not names:
            continue
        revision = "main" if args.latest else revision
        patterns = [p for n in names for p in PARTS[n][1]]
        # many small files: fetch them in parallel (the default of 8 workers takes ~20 min)
        snapshot_download(repo, repo_type="dataset", revision=revision, local_dir=ROOT,
                          allow_patterns=patterns, max_workers=32)
        print(f"{repo}@{revision[:12]}: {', '.join(names)}")


if __name__ == "__main__":
    main()
