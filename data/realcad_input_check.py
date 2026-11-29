"""How good are the estimated RealCAD measurements? Per part of a split: VGGT's photo-only
self-check flag, how far each VGGT camera is from the GT-fit camera of the same photo, whether
the silhouettes' visual hull is empty (cameras and masks contradict each other: no solid can
explain them), the number of usable views, and whether the GT is watertight.

    uv run python data/realcad_input_check.py            # test50 -> results/realcad/input_check.{md,csv}

Reads the built targets (data/realcad_targets.py) and the split's poses. The camera errors use
the GT-fit poses, so they are for analysis only; the flag and the hull test need no GT and can
be computed at test time.
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import mask_fit  # noqa: E402
from rig import load_rig_for  # noqa: E402

RC = ROOT / "data" / "realcad"
TGT = ROOT / "data" / "generated" / "targets"


def check(part: str, split: str) -> dict:
    img, cam = TGT / f"realcad_{split}" / part, TGT / f"realcad_{split}_gt" / part
    info = json.loads((img / "internal" / "info.json").read_text())
    q = json.loads((RC / split / "poses" / f"{part}.json").read_text()).get("quality", {})
    qg = json.loads((RC / f"{split}_gt" / "poses" / f"{part}.json").read_text()).get("quality", {})
    al = info.get("gt_alignment") or {}
    row = {"part": part, "vggt_flag": q.get("flag"), "views": len(info["views"]),
           "max_cam_rot_err_deg": max(al.get("rot_err_deg") or [float("nan")]),
           "cam_centre_rms": al.get("centre_rms"), "gt_fit_flag": qg.get("flag"),
           "gt_fit_mean_mask_iou": qg.get("mean_cad_mask_iou"),
           "gt_watertight": bool(trimesh.load(cam / "gt.stl", force="mesh").is_watertight)}
    for name, t in (("img", img), ("cam", cam)):
        if len(json.loads((t / "internal" / "info.json").read_text())["views"]) < 2:
            row[f"hull_{name}"] = "too few views"
            continue
        try:
            mask_fit.hull_bbox(t, load_rig_for(t))
            row[f"hull_{name}"] = "ok"
        except ValueError:
            row[f"hull_{name}"] = "empty"
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--split", default="test50")
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "realcad")
    args = ap.parse_args()
    parts = [l.strip().split("/")[-1] for l in (RC / args.split / "ids.txt").read_text().split() if l.strip()]
    with np.errstate(all="ignore"):
        rows = [check(p, args.split) for p in parts]
    args.out.mkdir(parents=True, exist_ok=True)
    with open(args.out / "input_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    rot = np.array([r["max_cam_rot_err_deg"] for r in rows], float)
    L = [f"# RealCAD {args.split}: how good are the estimated measurements?", "",
         f"{len(rows)} parts. Camera error = worst view's angle between the VGGT camera and the "
         "GT-fit camera of the same photo (analysis only: uses the GT). Flag and hull need no GT.", "",
         f"- VGGT self-check flags: {dict(Counter(r['vggt_flag'] for r in rows))}",
         f"- worst-view camera error: median {np.nanmedian(rot):.0f} deg; "
         f"> 30 deg on {int(np.sum(rot > 30))} of {len(rows)} parts",
         f"- visual hull, image-only (VGGT cameras): {dict(Counter(r['hull_img'] for r in rows))}",
         f"- visual hull, GT-fit cameras: {dict(Counter(r['hull_cam'] for r in rows))}",
         f"- views per part: {dict(Counter(r['views'] for r in rows))}",
         f"- GT watertight: {sum(r['gt_watertight'] for r in rows)} of {len(rows)}",
         f"- GT-fit flags: {dict(Counter(r['gt_fit_flag'] for r in rows))}", "",
         "| VGGT flag | parts | median worst-view camera error (deg) | empty hull (img) |",
         "|---|---|---|---|"]
    for flag in sorted({r["vggt_flag"] for r in rows}):
        rs = [r for r in rows if r["vggt_flag"] == flag]
        L.append(f"| {flag} | {len(rs)} | {np.nanmedian([r['max_cam_rot_err_deg'] for r in rs]):.0f} | "
                 f"{sum(r['hull_img'] == 'empty' for r in rs)} |")
    (args.out / "input_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
