"""How well does a camera set explain the SAM masks, given the TRUE shape? (uses the GT mesh: analysis only)

For a camera set, the GT mesh is placed (rotation, translation, scale: 7 dof) to maximise the mean IoU of its
silhouettes with the SAM masks, then the IoU is measured on exact mesh silhouettes at full resolution.
The same fit is run for every camera set, so they are compared on equal terms:
  gt      GT-fit cameras (fit_realcad_pose.py)
  vggt    VGGT's cameras as they are
  vggt_refined  VGGT's cameras after pose_consistency.refine (no flips)
  picked  the GT-free pick of pose_consistency.py (lowest refined consistency score)

Placement search: start from the similarity that maps the GT-fit camera centres onto this set's centres,
times each of the 24 axis-aligned turns of the mesh (so look-alike sides are not missed); the 4 best by
point-splat IoU at 192 px are polished with Powell; the best is scored exactly at 1024 x 768.

    python data/pose_mask_iou.py            # reads results/pose_consistency/scores.csv
"""
import argparse
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy import ndimage  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_consistency as pc  # noqa: E402
from eval_realcad_recon import R24_LIST  # noqa: E402

RC, ROOT = pc.RC, pc.ROOT
W, H = 1024, 768
LOW = 192 / W


def project(P, c2w, K, f=1.0):
    Xc = (P - c2w[:3, 3]) @ c2w[:3, :3]
    z = -Xc[:, 2]
    zs = np.where(z > 1e-6, z, np.nan)
    return f * (K[0, 0] * Xc[:, 0] / zs + K[0, 2]), f * (-K[1, 1] * Xc[:, 1] / zs + K[1, 2]), z


def splat(P, c2w, K, f):
    w, h = int(round(W * f)), int(round(H * f))
    u, v, z = project(P, c2w, K, f)
    ok = (z > 1e-6) & (u >= 0) & (u < w) & (v >= 0) & (v < h)
    m = np.zeros((h, w), bool)
    m[v[ok].astype(int), u[ok].astype(int)] = True
    return ndimage.binary_closing(m, iterations=2, border_value=0) | m


def exact(V, F, c2w, K):
    u, v, z = project(V, c2w, K)
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for tri in F:
        if (z[tri] > 1e-6).all():
            d.polygon([(u[i], v[i]) for i in tri], fill=1)
    return np.array(img, bool)


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def sim(x, R0, s0, t0):
    """x = (rotvec, translation, log scale) applied on top of (R0, s0, t0)"""
    return pc._rotvec(x[:3]) @ R0, s0 * np.exp(x[6]), t0 + x[3:6]


def umeyama(A, B):
    """similarity B ~ s R A + t"""
    ma, mb = A.mean(0), B.mean(0)
    A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0)
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = float((S * np.diag(D)).sum() / max((A0 ** 2).sum(), 1e-12))
    return R, s, mb - s * R @ ma


def fit_mesh(cams, gcams, masks, mesh, pts):
    keys = list(cams)
    low = {k: np.array(Image.fromarray(masks[k]).resize((int(W * LOW), int(H * LOW)), Image.NEAREST)) for k in keys}

    def cost(R, s, t):
        P = pts @ (s * R).T + t
        return 1 - np.mean([iou(splat(P, *cams[k], LOW), low[k]) for k in keys])

    # centre: the point nearest to every optical axis; size: from the mask areas (unit-sphere mesh)
    A, b = np.zeros((3, 3)), np.zeros(3)
    for k in keys:
        o, d = cams[k][0][:3, 3], -cams[k][0][:3, 2]
        M = np.eye(3) - np.outer(d, d)
        A += M
        b += M @ o
    t0 = np.linalg.lstsq(A, b, rcond=None)[0]
    s0 = float(np.median([np.sqrt(masks[k].sum() / np.pi) * np.linalg.norm(cams[k][0][:3, 3] - t0) / cams[k][1][0, 0] / 0.75
                          for k in keys]))
    # two kinds of start: (a) the similarity mapping the GT-fit camera centres onto these (exact for the GT-fit
    # cameras themselves), (b) mesh where the axes meet, sized from the masks (works when the layout is off)
    Ru, su, tu = umeyama(np.array([gcams[k][0][:3, 3] for k in keys]), np.array([cams[k][0][:3, 3] for k in keys]))
    cand = [(cost(Ru @ h, su, tu), Ru @ h, su, tu) for h in R24_LIST]
    cand += [(cost(R0 @ h, s0 * m, t0), R0 @ h, s0 * m, t0) for R0 in (Ru, np.eye(3)) for h in R24_LIST
             for m in (0.7, 0.85, 1.0, 1.2)]
    starts = sorted(cand, key=lambda c: c[0])[:6]
    best = None
    for _, Rs, ss, ts in starts:
        r = minimize(lambda x: cost(*sim(x, Rs, ss, ts)), np.zeros(7), method="Powell",
                     options={"maxfev": 800, "xtol": 1e-3, "ftol": 1e-4})
        if best is None or r.fun < best[0]:
            best = (r.fun, sim(r.x, Rs, ss, ts))
    R, s, t = best[1]
    V = np.asarray(mesh.vertices) @ (s * R).T + t
    F = np.asarray(mesh.faces)
    return {k: iou(exact(V, F, *cams[k]), masks[k]) for k in keys}


def picked_cams(part, variant, split):
    views = pc.load_views(part, split)
    gt = json.loads((RC / pc.gt_split(split) / "poses" / f"{part}.json").read_text())
    vg = json.loads((RC / split / "poses" / f"{part}.json").read_text())
    keys = [k for k in views if k in gt["views"] and k in vg["views"]]
    views = {k: views[k] for k in keys}
    vcams = pc.cams_of(vg, keys)
    c = dict(vcams)
    if variant != "as is":
        for k, deg in zip(keys[1:], map(int, variant.split("/"))):
            c[k] = (pc.rot_about([0, 0, 1], deg) @ vcams[k][0], vcams[k][1])
    picked = pc.refine(views, c, pc.score(views, c)["scale"])[0]
    vref = picked if variant == "as is" else pc.refine(views, vcams, pc.score(views, vcams)["scale"])[0]
    return picked, vcams, vref, pc.cams_of(gt, keys), gt, keys


def run_part(part, variant, cls, split):
    pcams, vcams, vref, gcams, gt, keys = picked_cams(part, variant, split)
    masks = {k: np.array(Image.open(RC / split / "images" / part / "mask" / f"{k}.png")) > 127 for k in keys}
    m = trimesh.load(RC / split / "meshes" / f"{part}.stl", force="mesh")
    m.apply_translation(-np.asarray(gt["centre"]))
    m.apply_scale(gt["scale"])
    pts = np.asarray(trimesh.sample.sample_surface(m, 40000, seed=0)[0])
    out = {"part": part, "picked_variant": variant, **cls}
    for name, cams in (("gt", gcams), ("vggt", vcams), ("vggt_refined", vref), ("picked", pcams)):
        r = fit_mesh(cams, gcams, masks, m, pts)
        out[f"iou_{name}"] = round(float(np.mean(list(r.values()))), 4)
        out[f"iou_{name}_min"] = round(float(min(r.values())), 4)
    out["iou_gt_fit_reported"] = gt.get("quality", {}).get("mean_cad_mask_iou")
    print(f"{part}: gt {out['iou_gt']:.3f}  vggt {out['iou_vggt']:.3f} ({cls['class_vggt']})  "
          f"picked {out['iou_picked']:.3f} ({cls['class_picked']})", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test50")
    ap.add_argument("--scores", type=Path, default=ROOT / "results" / "pose_consistency" / "scores.csv")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.scores, encoding="utf-8")))
    parts = sorted({r["part"] for r in rows} & set(a.ids or {r["part"] for r in rows}))
    jobs = []
    for p in parts:
        rs = [r for r in rows if r["part"] == p]
        b = min((r for r in rs if r["kind"] == "refined"), key=lambda r: float(r["score"]))
        v = next(r for r in rs if r["kind"] == "vggt")
        jobs.append((p, b["variant"], {"class_vggt": v["class"], "class_picked": b["class"]}, a.split))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(a.jobs) as ex:
        out = list(ex.map(run_part, *zip(*jobs)))
    dst = a.scores.parent / "mask_iou.csv"
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    L = ["# Mask IoU of the GT mesh placed under each camera set (SAM masks; GT mesh used, analysis only)", "",
         f"{len(out)} parts; mean over views per part, then over parts.", "",
         "| cameras | mean IoU | median | parts >= 0.9 | parts < 0.7 |", "|---|---|---|---|---|"]
    for name, lab in (("gt", "GT-fit"), ("vggt", "VGGT as is"), ("vggt_refined", "VGGT refined (no flips)"),
                      ("picked", "GT-free pick (flips + refined)")):
        x = np.array([o[f"iou_{name}"] for o in out])
        L.append(f"| {lab} | {x.mean():.3f} | {np.median(x):.3f} | {(x >= 0.9).sum()} | {(x < 0.7).sum()} |")
    L += ["", "By VGGT / pick class:", "", "| class | VGGT parts | VGGT IoU | picked parts | picked IoU |", "|---|---|---|---|---|"]
    for c in ("good", "aliased", "wrong"):
        v = [o["iou_vggt"] for o in out if o["class_vggt"] == c]
        p = [o["iou_picked"] for o in out if o["class_picked"] == c]
        L.append(f"| {c} | {len(v)} | {np.mean(v) if v else float('nan'):.3f} | {len(p)} | {np.mean(p) if p else float('nan'):.3f} |")
    md = "\n".join(L) + "\n"
    (a.scores.parent / "mask_iou.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
