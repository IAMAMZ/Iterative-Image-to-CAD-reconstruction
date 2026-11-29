"""Pack RealCAD photos + known cameras for MapAnything (run on a GPU, e.g. Kaggle:
data/mapanything_kaggle.ipynb), so its depth can replace a split's depth.npz.

    python data/mapanything_bundle.py                       # test50_gt95, all parts
    python data/mapanything_bundle.py --ids 00000797

Writes runs/_kaggle/mapanything_input.zip with, per part:
    <part>/rgb/<k>.jpg     the original photo (1024x768)
    <part>/mask/<k>.png    its SAM mask
    <part>/cams.json       per view: K (pixels of the photo) and c2w_cv_m, the camera-to-world
                           pose in OpenCV convention (+x right, +y down, +z forward) and METRES

The split's poses are in a normalised frame, p_n = (p_cad - centre) * scale with p_cad in metres
(see data/realcad_targets.py); they are turned back into metres, p = p_n / scale + centre, so
MapAnything gets metric cameras (is_metric_scale=True). data/mapanything_import.py undoes this.
Note: for the GT-fit splits these cameras (and their scale) come from fitting the GT CAD.
"""
import argparse
import json
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GL_TO_CV = np.diag([1.0, -1.0, -1.0, 1.0])     # flips the camera's y and z axes


def cams_metric(pose: dict) -> dict:
    centre, scale = np.asarray(pose["centre"], float), float(pose["scale"])
    views = {}
    for k, v in pose["views"].items():
        c2w = np.asarray(v["c2w"], float) @ GL_TO_CV
        c2w[:3, 3] = c2w[:3, 3] / scale + centre
        views[k] = {"K": v["K"], "c2w_cv_m": c2w.tolist()}
    return {"part": pose["id"], "image_size": pose["image_size"], "views": views}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", type=Path, default=ROOT / "data" / "realcad" / "test50_gt95")
    ap.add_argument("--ids", nargs="*", default=None)
    ap.add_argument("--out", type=Path, default=ROOT / "runs" / "_kaggle" / "mapanything_input.zip")
    args = ap.parse_args()
    ids = args.ids or [l.split("/")[-1] for l in (args.split / "ids.txt").read_text().split()]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as z:
        for part in ids:
            pose = json.loads((args.split / "poses" / f"{part}.json").read_text())
            if "centre" not in pose:
                raise SystemExit(f"{part}: no centre/scale in the pose (not a GT-fit split)")
            img = args.split / "images" / part
            for k in pose["views"]:
                z.write(img / "rgb" / f"{k}.jpg", f"{part}/rgb/{k}.jpg")
                z.write(img / "mask" / f"{k}.png", f"{part}/mask/{k}.png")
            z.writestr(f"{part}/cams.json", json.dumps(cams_metric(pose), indent=1))
            n += 1
        z.writestr("meta.json", json.dumps({"split": args.split.name, "parts": ids}, indent=1))
    print(f"{n} parts -> {args.out} ({args.out.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
