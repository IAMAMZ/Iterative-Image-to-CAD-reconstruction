"""How good are the estimated RealCAD measurements? Per part of a split: VGGT's photo-only
self-check flag, how far each VGGT camera is from the GT-fit camera of the same photo, whether
the silhouettes' visual hull is empty (cameras and masks contradict each other: no solid can
explain them), the number of usable views, and whether the GT is watertight.

Camera classes (pairs of views: the relative rotation of two VGGT cameras vs that of the GT-fit
cameras, so no frame registration is involved):
  good     every pair within 30 deg;
  aliased  off by more than 30 deg, but within 30 deg once a view may be turned by a symmetry of
           the part (eval_realcad_recon.symmetry_group): VGGT mistook look-alike sides. The true
           part still fits every mask, but the views no longer surround it (VGGT usually stacks
           two of them on one side), so the hull and the silhouettes constrain it less;
  wrong    off by more than 30 deg even then: the cameras contradict the part;
  1 view   no pair.
GT-free "camera separation": the smallest angle between two VGGT cameras. The photos of a part
were taken from different sides, so two cameras within a few degrees are a duplicate.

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
from eval_realcad_recon import symmetry_group  # noqa: E402

SEP_MIN = 25.0      # deg: GT-free certificate v2 needs every two VGGT cameras this far apart
GOOD = 30.0         # deg: camera classes (the errors split at 28 vs 58 deg, see the README)

RC = ROOT / "data" / "realcad"
TGT = ROOT / "data" / "generated" / "targets"


def _angle(R) -> float:
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def camera_pairs(part: str, split: str) -> dict:
    """Relative-rotation errors of the VGGT cameras (raw and modulo the part's symmetries) and
    the smallest separation of two VGGT / two GT-fit cameras. Uses the GT except `min_sep_deg`."""
    pred = json.loads((RC / split / "poses" / f"{part}.json").read_text())
    ref = json.loads((RC / f"{split}_gt" / "poses" / f"{part}.json").read_text())
    keys = [k for k in pred["views"] if k in ref["views"]]
    if len(keys) < 2:
        return {"cam_class": "1 view", "pair_err_raw_deg": None, "pair_err_sym_deg": None,
                "min_sep_deg": None, "gt_min_sep_deg": None}
    Rp = [np.asarray(pred["views"][k]["c2w"])[:3, :3].T for k in keys]   # object -> camera
    Rg = [np.asarray(ref["views"][k]["c2w"])[:3, :3].T for k in keys]
    m = trimesh.load(RC / split / "meshes" / f"{part}.stl", force="mesh")
    m.apply_translation(-np.asarray(ref["centre"]))
    m.apply_scale(ref["scale"])
    G = np.asarray(trimesh.sample.sample_surface(m, 20000, seed=0)[0])
    sym = symmetry_group(G)
    pairs = [(i, j) for i in range(len(keys)) for j in range(i + 1, len(keys))]
    raw = max(_angle((Rp[i] @ Rp[j].T) @ (Rg[i] @ Rg[j].T).T) for i, j in pairs)
    sy = max(min(_angle((Rp[i] @ Rp[j].T) @ (Rg[i] @ h @ Rg[j].T).T) for h in sym) for i, j in pairs)
    cls = "good" if raw <= GOOD else "aliased" if sy <= GOOD else "wrong"
    return {"cam_class": cls, "pair_err_raw_deg": round(raw, 1), "pair_err_sym_deg": round(sy, 1),
            "min_sep_deg": round(min(_angle(Rp[i] @ Rp[j].T) for i, j in pairs), 1),
            "gt_min_sep_deg": round(min(_angle(Rg[i] @ Rg[j].T) for i, j in pairs), 1)}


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
    row.update(camera_pairs(part, split))
    # GT-free certificates: v1 pre-registered (PLAN.md), v2 adds the camera separation
    row["cert_v1"] = row["vggt_flag"] == "ok" and row["hull_img"] == "ok"
    row["cert_v2"] = row["cert_v1"] and (row["min_sep_deg"] or 0) >= SEP_MIN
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
    cls = ["good", "aliased", "wrong", "1 view"]
    L += ["", "## Camera classes (pairs of views; see the script's docstring)", "",
          f"- {dict(Counter(r['cam_class'] for r in rows))}",
          "- raw pair errors fall in two groups: "
          f"{sorted(round(r['pair_err_raw_deg']) for r in rows if r['pair_err_raw_deg'] is not None)}",
          "- smallest separation of two GT-fit cameras, over all parts: "
          f"{min(r['gt_min_sep_deg'] for r in rows if r['gt_min_sep_deg'] is not None):.0f} deg",
          "", "| class | parts | VGGT cameras within 25 deg of each other | median smallest separation (deg) |",
          "|---|---|---|---|"]
    for c in cls:
        rs = [r for r in rows if r["cam_class"] == c]
        seps = [r["min_sep_deg"] for r in rs if r["min_sep_deg"] is not None]
        if rs:
            L.append(f"| {c} | {len(rs)} | {sum(s < SEP_MIN for s in seps)} | "
                     f"{np.median(seps) if seps else float('nan'):.0f} |")
    L += ["", "## GT-free certificates (which parts' measurements to trust)", "",
          "| certificate | parts | good | aliased | wrong | 1 view |", "|---|---|---|---|---|---|"]
    for key, name in (("cert_v1", "v1 (pre-registered): VGGT flag ok and a non-empty hull"),
                      ("cert_v2", f"v2: v1 and every two cameras ≥ {SEP_MIN:g} deg apart")):
        rs = [r for r in rows if r[key]]
        n = Counter(r["cam_class"] for r in rs)
        L.append(f"| {name} | {len(rs)} | " + " | ".join(str(n.get(c, 0)) for c in cls) + " |")
    seps = {t: sum(1 for r in rows if r["cert_v1"] and (r["min_sep_deg"] or 0) >= t) for t in (6, 15, 25, 31, 32, 45, 58)}
    L += ["", f"v2's threshold: parts kept for a separation threshold of {seps} deg "
          "(the same set anywhere from 6 to 31 deg)."]
    (args.out / "input_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
