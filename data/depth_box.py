"""Size box of the part from DEPTH, camera-free, and how close each candidate box's proportions are to the GT.

The round-0 prompt gives Gemini a size box; today it is the masks' visual hull through the estimated cameras
(refine.start_bbox "masks"; the depth box through the cameras when the hull is empty). Gemini copies it, and it
is an upper bound that is usually far too thick. Here:

  hull       the box refine.py gives Gemini today (start_bbox, --bbox-from masks), axis-aligned in the target
  depth_cam  start_bbox --bbox-from depth: all views' depth lifted with the cameras, axis-aligned
  fused      all views' masked depth lifted with the cameras into one cloud, then a fitted (oriented) box
  view       CAMERA-FREE: each view's masked depth lifted with that view's own intrinsics only (camera frame),
             a fitted box per view, the median of the per-view proportions. Each photo sees the top and two
             sides, so it measures all three sizes without the other views or any extrinsics.

Fitted box: minimum-volume oriented box of the points after trimming (pixels near the mask edge dropped;
points outside the 2-98 % range along the box axes dropped, then the box refitted). Proportions are the
sorted sizes over the longest, so frames and units do not matter.

Score per box: IoU of the two boxes (sorted sizes, centred, best uniform scale) - the 3D IoU a box-shaped
program with these proportions would get against a box with the GT's - and the error of the shortest/longest
ratio (thickness), which the hull gets worst.

    python data/depth_box.py            # 50 parts of test50_v2 -> results/depth_box/
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RC = ROOT / "data" / "realcad"
TG = ROOT / "data" / "generated" / "targets"
ERODE = 4
N_PTS = 20000


def trimmed_box(P, q=2.0):
    """minimum-volume oriented box of P, refitted on the points inside the q..100-q % range along its axes
    -> sorted sizes (descending)"""
    P = np.asarray(P, float)
    if len(P) < 50:
        return None
    for _ in range(2):
        T, _ = trimesh.bounds.oriented_bounds(P)
        X = P @ T[:3, :3].T + T[:3, 3]
        lo, hi = np.percentile(X, q, 0), np.percentile(X, 100 - q, 0)
        keep = ((X >= lo) & (X <= hi)).all(1)
        P = P[keep]
    T, ext = trimesh.bounds.oriented_bounds(P)
    return np.sort(np.asarray(ext, float))[::-1]


def target_sizes(target_dir, erode=3, q=0.0):
    """camera-free size estimate for a refine.py target: each view's masked depth (internal/depth.npz, the
    512 px crops) lifted with that view's intrinsics only, a trimmed fitted box per view, the median of the
    per-view proportions. -> (proportions longest..shortest with longest 1, number of views) or (None, 0)"""
    import layout
    from rig import cam_K, load_rig_for
    target_dir = Path(target_dir)
    rig = load_rig_for(target_dir)
    dep = np.load(layout.depth(target_dir))
    per = []
    for cam in rig["cameras"]:
        n = cam["name"]
        mp = layout.render(target_dir, n, "_mask")
        if n not in dep.files or not mp.exists():
            continue
        m = ndimage.binary_erosion(np.array(Image.open(mp).convert("L")) > 127, iterations=erode)
        D = dep[n].astype(np.float32)
        vv, uu = np.nonzero(m & (D > 0) & np.isfinite(D))
        if len(vv) < 50:
            continue
        idx = np.random.default_rng(0).choice(len(vv), min(N_PTS, len(vv)), replace=False)
        u, v, z = uu[idx].astype(float), vv[idx].astype(float), D[vv[idx], uu[idx]].astype(float)
        K = np.asarray(cam_K(cam, rig), float)
        # q=0: no trimming along the box axes. The 2 % trim read thin plates ~0.6x too thin (results/depth_box/tune.md)
        b = trimmed_box(np.stack([(u - K[0, 2]) / K[0, 0] * z, -(v - K[1, 2]) / K[1, 1] * z, -z], 1), q)
        if b is not None:
            per.append(prop(b))
    return (np.median(np.array(per), 0), len(per)) if per else (None, 0)


def view_points(part, split="test50_v2"):
    """{view: (masked depth pixels lifted in that view's camera frame, K)}"""
    d = RC / split / "images" / part
    dep = np.load(d / "depth.npz")
    pose = json.loads((RC / split / "poses" / f"{part}.json").read_text())
    out = {}
    for k in dep.files:
        mp = d / "mask" / f"{k}.png"
        if not mp.exists() or k not in pose["views"]:
            continue
        m = ndimage.binary_erosion(np.array(Image.open(mp)) > 127, iterations=ERODE)
        D = dep[k].astype(np.float32)
        vv, uu = np.nonzero(m & (D > 0) & np.isfinite(D))
        if len(vv) < 50:
            continue
        idx = np.random.default_rng(0).choice(len(vv), min(N_PTS, len(vv)), replace=False)
        u, v, z = uu[idx].astype(float), vv[idx].astype(float), D[vv[idx], uu[idx]].astype(float)
        K = np.asarray(pose["views"][k]["K"], float)
        Xc = np.stack([(u - K[0, 2]) / K[0, 0] * z, -(v - K[1, 2]) / K[1, 1] * z, -z], 1)
        out[k] = (Xc, np.asarray(pose["views"][k]["c2w"], float))
    return out


def prop(e):
    e = np.sort(np.asarray(e, float))[::-1]
    return e / e[0]


def box_iou(a, b):
    """IoU of two centred boxes with sorted sizes a, b at the best uniform scale of a"""
    a, b = np.sort(a)[::-1], np.sort(b)[::-1]
    best = 0.0
    for s in np.geomspace(0.3, 3, 400) * (np.prod(b) / np.prod(a)) ** (1 / 3):
        i = np.prod(np.minimum(a * s, b))
        best = max(best, i / (np.prod(a * s) + np.prod(b) - i))
    return best


def part_boxes(part):
    import realcad_eval as rce
    import refine
    from rig import load_rig_for
    gt = rce.gt_cad(part, RC / "test50")
    out = {"part": part, "gt": prop(gt.extents)}
    tgt = TG / "realcad_test50_v2_pc" / part
    rig = load_rig_for(tgt)
    for name, src in (("hull", "masks"), ("depth_cam", "depth")):
        lo, hi, used, _ = refine.start_bbox(tgt, rig, src)
        out[name] = None if lo is None else prop(hi - lo)
        if name == "hull":
            out["hull_source"] = used
    vp = view_points(part)
    # fused: the picked cameras and the depth rescaled to them (test50_v2_pc)
    vpc = view_points(part, "test50_v2_pc")
    if len(vpc) >= 2:
        P = np.concatenate([X @ c2w[:3, :3].T + c2w[:3, 3] for X, c2w in vpc.values()])
        b = trimmed_box(P)
        out["fused"] = None if b is None else prop(b)
    else:
        out["fused"] = None
    per = [trimmed_box(X) for X, _ in vp.values()]
    per = [prop(b) for b in per if b is not None]
    out["view"] = np.median(np.array(per), 0) if per else None
    out["view_n"] = len(per)
    return out


def main():
    ids = [l.strip().split("/")[-1] for l in (RC / "test50_v2" / "ids.txt").read_text().splitlines() if l.strip()]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(10) as ex:
        rows = list(ex.map(part_boxes, ids))
    dst = ROOT / "results" / "depth_box"
    dst.mkdir(parents=True, exist_ok=True)
    BOX = [("hull", "hull (given to Gemini today)"), ("depth_cam", "depth through the cameras (axis-aligned)"),
           ("fused", "depth, all views fused with the cameras (fitted box)"),
           ("view", "depth, each view on its own (camera-free, fitted box)")]
    with open(dst / "boxes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["part", "gt_mid", "gt_thin"] + [f"{k}_{x}" for k, _ in BOX for x in ("mid", "thin", "iou")]
                   + ["hull_source", "view_n"])
        for r in rows:
            line = [r["part"], *np.round(r["gt"][1:], 3)]
            for k, _ in BOX:
                b = r[k]
                line += ["", "", ""] if b is None else [*np.round(b[1:], 3), round(box_iou(b, r["gt"]), 3)]
            w.writerow(line + [r["hull_source"], r["view_n"]])
    L = ["# Size box from depth vs the box Gemini gets today (proportions vs the GT CAD)", "",
         f"{len(rows)} parts of test50_v2 (new SAM masks, re-run VGGT depth; picked cameras for the camera-based "
         "boxes). Box IoU: a box with these proportions against a box with the GT's (centred, best uniform scale); "
         "1 = same proportions. Thickness error: |log(shortest/longest) - GT's|, as a factor.", "",
         "| box | parts | mean box IoU | median | box IoU >= 0.8 | thickness off by (median factor) | worse than hull |",
         "|---|---|---|---|---|---|---|"]
    hull = {r["part"]: box_iou(r["hull"], r["gt"]) for r in rows if r["hull"] is not None}
    for k, lab in BOX:
        rs = [r for r in rows if r[k] is not None]
        ious = np.array([box_iou(r[k], r["gt"]) for r in rs])
        th = np.array([abs(np.log(r[k][2] / r["gt"][2])) for r in rs])
        worse = sum(box_iou(r[k], r["gt"]) < hull[r["part"]] - 0.02 for r in rs if r["part"] in hull)
        L.append(f"| {lab} | {len(rs)} | {ious.mean():.3f} | {np.median(ious):.3f} | {(ious >= 0.8).sum()} | "
                 f"x{np.exp(np.median(th)):.2f} | {worse if k != 'hull' else '-'} |")
    L += ["", f"Hull source: {sum(r['hull_source'] == 'hull' for r in rows)} hull, "
          f"{sum(r['hull_source'] == 'depth' for r in rows)} fell back to the depth box (hull empty).", "",
          "| part | GT | hull | depth cam | fused | per view |", "|---|---|---|---|---|---|"]
    f = lambda b: "–" if b is None else "1 : " + " : ".join(f"{x:.2f}" for x in b[1:])
    for r in rows:
        L.append(f"| {r['part']} | {f(r['gt'])} | {f(r['hull'])} | {f(r['depth_cam'])} | {f(r['fused'])} | {f(r['view'])} |")
    md = "\n".join(L) + "\n"
    (dst / "README.md").write_text(md, encoding="utf-8")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
