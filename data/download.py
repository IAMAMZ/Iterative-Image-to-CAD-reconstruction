"""Fetch the prepared dataset inputs from Hugging Face into data/.

    uv run python data/download.py                    # the pinned revision (reproducible)
    uv run python data/download.py --revision main    # latest upload
    uv run python data/download.py --only realcad     # one dataset folder

reads   hf://datasets/CSC2529/image-to-cad-data  (private: `hf auth login` with a CSC2529 member token)
writes  data/deepcad/, data/fusion360/, data/realcad/   (same paths the code has always used)

Files are cached by huggingface_hub, so re-running only fetches what changed.
"""
import argparse
from pathlib import Path

from huggingface_hub import snapshot_download

REPO_ID = "CSC2529/image-to-cad-data"
# Bump after uploading new data, so every checkout of the code names the data it was run on.
REVISION = "6a50b7f32927780754f728a5f5a37d2e4423b0ac"
FOLDERS = ("deepcad", "fusion360", "realcad")
ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--revision", default=REVISION, help="dataset commit, branch or tag (default: pinned)")
    ap.add_argument("--only", choices=FOLDERS, action="append", help="fetch just this folder (repeatable)")
    args = ap.parse_args()

    folders = args.only or FOLDERS
    path = snapshot_download(
        REPO_ID,
        repo_type="dataset",
        revision=args.revision,
        local_dir=ROOT,
        allow_patterns=[f"data/{f}/*" for f in folders],
    )
    print(f"{REPO_ID}@{args.revision} -> {Path(path) / 'data'} ({', '.join(folders)})")


if __name__ == "__main__":
    main()
