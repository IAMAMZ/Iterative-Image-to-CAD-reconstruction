"""Image-only split with the GT-free cameras picked by data/pose_consistency.py (no GT anywhere).

Per part: VGGT's cameras and their 90/180/270 deg view turns are scored by cross-view mask + depth
consistency; VGGT as is and the top flips are refined locally; the lowest refined score wins
(results/pose_consistency/scores.csv says which). Its cameras replace VGGT's in poses/<id>.json and
VGGT's depth is multiplied by the refined depth scale, so cameras and depth share units. The frame
stays VGGT's object frame (view 1 is not moved). Parts with fewer than 2 views with depth have no
pick and keep VGGT's cameras.

Default: the paper's VGGT run (data/realcad/test50, scores results/pose_consistency) -> data/realcad/test50_pc.
--vggt v2: the re-run VGGT (test50_v2, scores results/pose_consistency_v2) -> data/realcad/test50_v2_pc.

    python data/pose_consistency.py [--vggt v2]            # score the candidate cameras (once)
    python data/consistency_pose_split.py [--vggt v2]      # write the split
    python data/realcad_targets.py --split data/realcad/test50_pc     # (or test50_v2_pc) build the targets
"""
import argparse
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import csv
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_consistency as pc  # noqa: E402

RC = pc.RC


def one(p, a, rows):
    dst = a.out / "images" / p
    dst.mkdir(exist_ok=True)
    for sub in ("rgb", "mask"):
        if (dst / sub).exists():
            shutil.rmtree(dst / sub)
        shutil.copytree(a.src / "images" / p / sub, dst / sub)
    for f in a.src.joinpath("meshes").glob(f"{p}.*"):
        shutil.copy2(f, a.out / "meshes" / f.name)
    pose = json.loads((a.src / "poses" / f"{p}.json").read_text())
    dep = dict(np.load(a.src / "images" / p / "depth.npz"))
    ref = [r for r in rows if r["part"] == p and r["kind"] == "refined"]
    if not ref:
        note = "no pick (fewer than 2 views with depth): VGGT's cameras as is"
    else:
        b = min(ref, key=lambda r: float(r["score"]))
        views = pc.load_views(p, a.src.name)
        keys = [k for k in views if k in pose["views"]]
        views = {k: views[k] for k in keys}
        vc = pc.cams_of(pose, keys)
        c = dict(vc)
        if b["variant"] != "as is":
            for k, deg in zip(keys[1:], map(int, b["variant"].split("/"))):
                c[k] = (pc.rot_about([0, 0, 1], deg) @ vc[k][0], vc[k][1])
        cams, s = pc.refine(views, c, pc.score(views, c)["scale"])
        got = pc.score(views, cams, s * np.exp(np.linspace(-0.1, 0.1, 5)))
        for k in keys:
            pose["views"][k]["c2w"] = cams[k][0].tolist()
        dep = {k: (v.astype(np.float32) * s).astype(v.dtype) for k, v in dep.items()}
        note = (f"pick {b['variant']} (turns of views 2.. about +Z, deg), refined; depth x {s:.3f}; "
                f"consistency score {got['score']:.3f} (VGGT as is: "
                f"{next(float(r['score']) for r in rows if r['part'] == p and r['kind'] == 'vggt'):.3f})")
    pose["source"] = ("VGGT-1B cameras re-picked and refined by cross-view mask + depth consistency "
                      "(data/pose_consistency.py; no CAD, no GT); depth: VGGT's, rescaled to the cameras")
    pose["consistency_pick"] = note
    (a.out / "poses" / f"{p}.json").write_text(json.dumps(pose, indent=1) + "\n")
    np.savez_compressed(dst / "depth.npz", **dep)
    return f"{p}: {note}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--vggt", default="paper", choices=["paper", "v2"],
                    help="paper = the paper's VGGT run (test50, default); v2 = the re-run VGGT (test50_v2)")
    ap.add_argument("--src", type=Path, default=None, help="default data/realcad/test50 (--vggt v2: test50_v2)")
    ap.add_argument("--out", type=Path, default=None, help="default <src>_pc")
    ap.add_argument("--scores", type=Path, default=None,
                    help="default results/pose_consistency/scores.csv (--vggt v2: pose_consistency_v2)")
    ap.add_argument("--ids", nargs="*", default=None)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    a.src = a.src or RC / ("test50" if a.vggt == "paper" else "test50_v2")
    a.out = a.out or a.src.with_name(a.src.name + "_pc")
    a.scores = a.scores or pc.ROOT / "results" / ("pose_consistency" + ("_v2" if a.vggt == "v2" else "")) / "scores.csv"
    lines = [l.strip() for l in (a.src / "ids.txt").read_text().splitlines() if l.strip()]
    ids = a.ids or [l.split("/")[-1] for l in lines]
    rows = list(csv.DictReader(open(a.scores, encoding="utf-8")))
    for sub in ("images", "meshes", "poses"):
        (a.out / sub).mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(a.jobs) as ex:
        for msg in ex.map(one, ids, [a] * len(ids), [rows] * len(ids)):
            print(msg, flush=True)
    have = {d.name for d in (a.out / "images").iterdir() if d.is_dir()}
    (a.out / "ids.txt").write_text("\n".join(l for l in lines if l.split("/")[-1] in have) + "\n")


if __name__ == "__main__":
    main()
