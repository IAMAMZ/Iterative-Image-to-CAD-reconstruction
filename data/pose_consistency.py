"""GT-free cross-view consistency score for a set of RealCAD cameras, and a test of whether it can tell
good cameras from wrong ones.

The score asks one question: do the cameras make the views agree with each other? No capture model (no
turntable, no shared elevation or focal). For every ordered pair of views (a, b), the masked pixels of
view a are lifted to 3D with a's predicted depth and a's camera, then projected into view b:
  * silhouette term: fraction of the points that land outside b's mask (dilated a few px) or behind b.
    Occlusion cannot excuse this: every point of the part projects inside b's silhouette.
  * free-space term: fraction of the points that land in FRONT of b's own depth by more than TAU
    (relative). b sees through that spot to a farther surface, so a point there contradicts b.
    Points behind b's depth are just occluded and cost nothing.
  score = mean over ordered pairs of (silhouette + free-space); worst = the same for the worst pair.
One global depth scale s is searched (the depth and the cameras may be in different units); it is the
only free parameter. Symmetric look-alikes pass by design: the views agree when two cameras sit on
look-alike sides.

Inputs: SAM 3 masks and VGGT depth (data/realcad/<split>/images/<id>/{mask,depth.npz}), no CAD, no GT.
The GT (GT-fit cameras + mesh symmetries) is used only to label candidates good / aliased / wrong,
the same classes as realcad_input_check.py.

Candidates per part:
  gt          the GT-fit cameras (an upper reference)
  gt_rot      one GT camera turned about the table normal by 90/180/270 deg (labelled by the symmetries)
  gt_stack    every camera put on view 1's spot (the "all views on one spot" case)
  vggt        VGGT's cameras
  vggt_flip   VGGT's cameras with views 2..n each turned by 0/90/180/270 deg about VGGT's up axis
              (all combinations): the GT-free search. `best` = the lowest-scoring combination.

    python data/pose_consistency.py                     # test50 -> results/pose_consistency/
    python data/pose_consistency.py --ids 00010361 -v
"""
import argparse
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import csv
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data"))
from eval_realcad_recon import symmetry_group  # noqa: E402

RC = ROOT / "data" / "realcad"
GOOD = 30.0          # deg, as realcad_input_check.py
TAU = 0.03           # relative depth tolerance of the free-space term
N_PTS = 3000         # points sampled per view
ERODE, DILATE = 3, 4 # px: sample away from the mask edge (depth is unreliable there), forgive small mask errors
SCALES = np.exp(np.linspace(np.log(0.4), np.log(2.5), 37))
TOP = 8              # flips refined per part (plus VGGT as is)


# ------------------------------------------------------------------ data
def gt_split(split):
    """GT-fit split of the same photos: <split>_gt, else <base>_gt (test50_v2 -> test50_gt)"""
    return f"{split}_gt" if (RC / f"{split}_gt").exists() else f"{split.split('_')[0]}_gt"


def load_views(part, split):
    d = RC / split / "images" / part
    dep = np.load(d / "depth.npz")
    views = {}
    for k in sorted(dep.files):
        mp = d / "mask" / f"{k}.png"
        if not mp.exists():
            continue
        m = np.array(Image.open(mp)) > 127
        D = dep[k].astype(np.float32)
        src = ndimage.binary_erosion(m, iterations=ERODE) & (D > 0)
        vv, uu = np.nonzero(src)
        if len(vv) == 0:
            continue
        idx = np.random.default_rng(0).choice(len(vv), min(N_PTS, len(vv)), replace=False)
        views[k] = {"mask": ndimage.binary_dilation(m, iterations=DILATE), "D": D,
                    "uv": np.stack([uu[idx], vv[idx]], 1).astype(np.float64), "d": D[vv[idx], uu[idx]].astype(np.float64)}
    return views


def cams_of(pose_json, keys):
    return {k: (np.asarray(pose_json["views"][k]["c2w"], float), np.asarray(pose_json["views"][k]["K"], float))
            for k in keys if k in pose_json["views"]}


# ------------------------------------------------------------------ score
def _lift(v, c2w, K, s):
    """masked pixels of a view -> world points (OpenGL camera: x right, y up, looks down -z)"""
    u, w = v["uv"][:, 0], v["uv"][:, 1]
    z = s * v["d"]
    Xc = np.stack([(u - K[0, 2]) / K[0, 0] * z, -(w - K[1, 2]) / K[1, 1] * z, -z], 1)
    return Xc @ c2w[:3, :3].T + c2w[:3, 3]


def _pair(Xw, vb, c2w, K, s):
    Xb = (Xw - c2w[:3, 3]) @ c2w[:3, :3]
    z = -Xb[:, 2]
    H, W = vb["mask"].shape
    front = z > 1e-6
    zs = np.where(front, z, 1.0)
    u = np.round(K[0, 0] * Xb[:, 0] / zs + K[0, 2]).astype(int)
    w = np.round(-K[1, 1] * Xb[:, 1] / zs + K[1, 2]).astype(int)
    inb = front & (u >= 0) & (u < W) & (w >= 0) & (w < H)
    uc, wc = np.clip(u, 0, W - 1), np.clip(w, 0, H - 1)
    inside = inb & vb["mask"][wc, uc]
    Db = s * vb["D"][wc, uc]
    viol = inside & (Db > 0) & (z < Db * (1 - TAU))
    return 1.0 - inside.mean(), viol.mean()


def score(views, cams, scales=SCALES):
    """min over the global depth scale of the mean pair score; returns dict"""
    keys = [k for k in views if k in cams]
    pairs = [(a, b) for a in keys for b in keys if a != b]
    if not pairs:
        return None
    best = None
    for s in scales:
        lifted = {a: _lift(views[a], *cams[a], s) for a in keys}
        r = np.array([_pair(lifted[a], views[b], *cams[b], s) for a, b in pairs])
        tot = r.sum(1)
        cand = (tot.mean(), tot.max(), r[:, 0].mean(), r[:, 1].mean(), s)
        if best is None or cand[0] < best[0]:
            best = cand
    return dict(zip(("score", "worst", "sil", "free", "scale"), best))


# ------------------------------------------------------------------ local refinement (smooth version of the score)
def _rotvec(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * Kx + (1 - np.cos(th)) * Kx @ Kx


def _apply(cams, keys, x):
    out = {keys[0]: cams[keys[0]]}
    for i, k in enumerate(keys[1:]):
        w, t = x[6 * i:6 * i + 3], x[6 * i + 3:6 * i + 6]
        T = np.eye(4)
        T[:3, :3] = _rotvec(w)
        T[:3, 3] = t
        out[k] = (T @ cams[k][0], cams[k][1])
    return out


def refine(views, cams, s0, n_sub=600):
    """Move views 2..n (6 dof each) and the depth scale to minimise a smooth version of the score:
    distance outside b's mask (px / 20, capped at 1) and depth in front of b's surface (relative, beyond TAU,
    / 0.1, capped at 1). View 1 stays fixed (gauge). Returns the moved cameras."""
    from scipy.optimize import least_squares
    keys = [k for k in views if k in cams]
    dts = {k: np.minimum(ndimage.distance_transform_edt(~v["mask"]), 40.0) for k, v in views.items()}
    sub = {k: {**v, "uv": v["uv"][:n_sub], "d": v["d"][:n_sub]} for k, v in views.items()}
    pairs = [(a, b) for a in keys for b in keys if a != b]

    def res(x):
        c, s = _apply(cams, keys, x[:-1]), s0 * np.exp(x[-1])
        out = []
        for a, b in pairs:
            Xw = _lift(sub[a], *c[a], s)
            c2w, K = c[b]
            Xb = (Xw - c2w[:3, 3]) @ c2w[:3, :3]
            z = np.maximum(-Xb[:, 2], 1e-3)
            u = K[0, 0] * Xb[:, 0] / z + K[0, 2]
            w = -K[1, 1] * Xb[:, 1] / z + K[1, 2]
            H, W = views[b]["mask"].shape
            uc, wc = np.clip(u, 0, W - 1), np.clip(w, 0, H - 1)
            off = np.hypot(u - uc, w - wc)
            dt = ndimage.map_coordinates(dts[b], [wc, uc], order=1, mode="nearest") + off
            Db = s * views[b]["D"][np.round(wc).astype(int), np.round(uc).astype(int)]
            fr = np.where(Db > 0, np.clip(((Db - z) / np.maximum(Db, 1e-6) - TAU) / 0.1, 0, 1), 0)
            out += [np.minimum(dt / 20.0, 1.0), fr]
        return np.concatenate(out)

    x0 = np.zeros(6 * (len(keys) - 1) + 1)
    r = least_squares(res, x0, loss="soft_l1", f_scale=0.3, diff_step=1e-3, max_nfev=60)
    return _apply(cams, keys, r.x[:-1]), s0 * float(np.exp(r.x[-1]))


# ------------------------------------------------------------------ labels (GT, analysis only)
def _angle(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def classify(cams, gt_cams, sym):
    keys = [k for k in cams if k in gt_cams]
    Rp = [cams[k][0][:3, :3].T for k in keys]
    Rg = [gt_cams[k][0][:3, :3].T for k in keys]
    pairs = [(i, j) for i in range(len(keys)) for j in range(i + 1, len(keys))]
    raw = max(_angle((Rp[i] @ Rp[j].T) @ (Rg[i] @ Rg[j].T).T) for i, j in pairs)
    sy = max(min(_angle((Rp[i] @ Rp[j].T) @ (Rg[i] @ h @ Rg[j].T).T) for h in sym) for i, j in pairs)
    return ("good" if raw <= GOOD else "aliased" if sy <= GOOD else "wrong"), round(raw, 1), round(sy, 1)


def rot_about(axis, deg):
    return trimesh.transformations.rotation_matrix(np.radians(deg), axis)


# ------------------------------------------------------------------ per part
def run_part(part, split, verbose=False):
    views = load_views(part, split)
    gt = json.loads((RC / gt_split(split) / "poses" / f"{part}.json").read_text())
    vg = json.loads((RC / split / "poses" / f"{part}.json").read_text())
    keys = [k for k in views if k in gt["views"] and k in vg["views"]]
    if len(keys) < 2:
        return []
    views = {k: views[k] for k in keys}
    gcams, vcams = cams_of(gt, keys), cams_of(vg, keys)

    m = trimesh.load(RC / split / "meshes" / f"{part}.stl", force="mesh")
    m.apply_translation(-np.asarray(gt["centre"]))
    m.apply_scale(gt["scale"])
    sym = symmetry_group(np.asarray(trimesh.sample.sample_surface(m, 20000, seed=0)[0]))

    rows, kept = [], {}

    def add(kind, cams, extra="", scales=SCALES):
        sc = score(views, cams, scales)
        kept[(kind, extra)] = (cams, sc["scale"])
        cls, raw, sy = classify(cams, gcams, sym)
        rows.append({"part": part, "kind": kind, "variant": extra, "class": cls, "pair_err_raw": raw,
                     "pair_err_sym": sy, **{k: round(v, 4) for k, v in sc.items()}})
        if verbose:
            print(f"  {kind:9s} {extra:14s} {cls:8s} raw {raw:6.1f} sym {sy:6.1f}  score {sc['score']:.3f} "
                  f"(sil {sc['sil']:.3f} free {sc['free']:.3f} worst {sc['worst']:.3f} s {sc['scale']:.2f})")

    add("gt", gcams)
    up_g = np.asarray(gt.get("table_up", [0, 0, 1]), float)
    for k in keys[1:]:
        for deg in (90, 180, 270):
            T = rot_about(up_g, deg)
            add("gt_rot", {**gcams, k: (T @ gcams[k][0], gcams[k][1])}, f"v{k}{deg:+d}")
    add("gt_stack", {k: gcams[keys[0]] for k in keys})
    add("vggt", vcams)
    for combo in itertools.product((0, 90, 180, 270), repeat=len(keys) - 1):
        if not any(combo):
            continue
        c = dict(vcams)
        for k, deg in zip(keys[1:], combo):
            c[k] = (rot_about([0, 0, 1], deg) @ vcams[k][0], vcams[k][1])
        add("vggt_flip", c, "/".join(map(str, combo)))

    # refine VGGT as is + the TOP lowest-scoring flips, then compare the refined scores
    flips = sorted((r for r in rows if r["kind"] == "vggt_flip"), key=lambda r: r["score"])[:TOP]
    for kind, var in [("vggt", "")] + [("vggt_flip", r["variant"]) for r in flips] + [("gt", "")]:
        cams, s0 = kept[(kind, var)]
        c, s = refine(views, cams, s0)
        add("gt_refined" if kind == "gt" else "refined", c, var or "as is", s * np.exp(np.linspace(-0.1, 0.1, 5)))
    return rows


# ------------------------------------------------------------------ analysis
def auc(pos, neg):
    """P(score of an ok candidate < score of a wrong one); ties count half"""
    if not pos or not neg:
        return float("nan")
    p, n = np.asarray(pos)[:, None], np.asarray(neg)[None, :]
    return float((p < n).mean() + 0.5 * (p == n).mean())


def summarize(rows):
    L = ["# GT-free cross-view consistency of RealCAD cameras", "",
         "Score = mean over view pairs of (fraction of a view's lifted depth points outside another view's mask "
         f"+ fraction in front of its depth by > {TAU:.0%}); lower is better. Masks: SAM 3. Depth: VGGT. "
         "Labels (good / aliased / wrong) use the GT-fit cameras and the mesh symmetries, analysis only.", ""]
    by, ref = defaultdict(list), defaultdict(list)
    for r in rows:
        (ref if r["kind"] in ("refined", "gt_refined") else by)[r["part"]].append(r)
    ok = lambda r: r["class"] in ("good", "aliased")  # noqa: E731
    L.append("## Unrefined candidates (does the score see wrong cameras?)")
    L.append("")

    # 1. within a part: does the score rank ok candidates above wrong ones?
    for key in ("score", "worst"):
        a = [auc([r[key] for r in rs if ok(r)], [r[key] for r in rs if not ok(r)]) for rs in by.values()]
        a = [x for x in a if x == x]
        L.append(f"- within-part AUC (ok < wrong), `{key}`: median {np.median(a):.3f}, mean {np.mean(a):.3f} "
                 f"over {len(a)} parts")
    gt_rank = [sorted(r["score"] for r in rs).index(next(r["score"] for r in rs if r["kind"] == "gt")) for rs in by.values()]
    L.append(f"- GT cameras are the lowest-scoring candidate in {sum(x == 0 for x in gt_rank)}/{len(gt_rank)} parts")
    rot = [(r, next(g for g in by[r['part']] if g['kind'] == 'gt')) for r in rows if r["kind"] == "gt_rot"]
    for c in ("aliased", "wrong"):
        rs = [(r, g) for r, g in rot if r["class"] == c]
        if rs:
            L.append(f"- one GT camera turned ({c}, {len(rs)} cases): scores above GT in "
                     f"{sum(r['score'] > g['score'] for r, g in rs)}, median score {np.median([r['score'] for r, _ in rs]):.3f} "
                     f"vs GT {np.median([g['score'] for _, g in rs]):.3f}")
    st = [r for r in rows if r["kind"] == "gt_stack"]
    L.append(f"- all cameras on one spot: classes {dict(Counter(r['class'] for r in st))}; median score "
             f"{np.median([r['score'] for r in st]):.3f}")

    # 2. the GT-free search over flips of VGGT's views
    L += ["", "## Picking among VGGT's cameras and their 90/180/270 deg flips by the score (GT-free)", "",
          "| | good | aliased | wrong |", "|---|---|---|---|"]
    vg = [r for r in rows if r["kind"] == "vggt"]
    parts = list(by)
    best_raw = [min((r for r in by[p] if r["kind"] in ("vggt", "vggt_flip")), key=lambda r: r["score"]) for p in parts]
    best = [min((r for r in ref[p] if r["kind"] == "refined"), key=lambda r: r["score"]) for p in parts]
    oracle = [min((r for r in ref[p] if r["kind"] == "refined"), key=lambda r: (not ok(r), r["pair_err_sym"]))
              for p in parts]
    gref = [next(r for r in ref[p] if r["kind"] == "gt_refined") for p in parts]
    for name, rs in (("VGGT as is", vg), ("lowest raw score of the 64 (GT-free)", best_raw),
                     (f"refine VGGT + top {TOP} flips, lowest refined score (GT-free)", best),
                     ("best refined candidate (oracle)", oracle), ("GT cameras after the same refinement", gref)):
        c = Counter(r["class"] for r in rs)
        L.append(f"| {name} | {c['good']} | {c['aliased']} | {c['wrong']} |")
    L += ["", "Score as a GT-free flag across parts (AUC, ok parts score lower): VGGT as is "
          f"{auc([r['score'] for r in vg if ok(r)], [r['score'] for r in vg if not ok(r)]):.3f}; picked "
          f"{auc([r['score'] for r in best if ok(r)], [r['score'] for r in best if not ok(r)]):.3f}",
          "",
          "## Per part", "",
          "| part | VGGT | score | picked (refined) | score | GT | GT refined | ok among refined |",
          "|---|---|---|---|---|---|---|---|"]
    for p, b, gr in zip(parts, best, gref):
        v = next(r for r in by[p] if r["kind"] == "vggt")
        g = next(r for r in by[p] if r["kind"] == "gt")
        rr = [r for r in ref[p] if r["kind"] == "refined"]
        L.append(f"| {p} | {v['class']} | {v['score']:.3f} | {b['class']} ({b['variant']}) | {b['score']:.3f} | "
                 f"{g['score']:.3f} | {gr['score']:.3f} ({gr['class']}) | {sum(ok(r) for r in rr)}/{len(rr)} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default=None, help="default test50 (the paper's VGGT run)")
    ap.add_argument("--vggt", default="paper", choices=["paper", "v2"],
                    help="paper = data/realcad/test50 (default); v2 = the re-run VGGT, test50_v2")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--out", type=Path, default=None, help="default results/pose_consistency[_<split suffix>]")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    a.split = a.split or ("test50" if a.vggt == "paper" else "test50_v2")
    a.out = a.out or ROOT / "results" / ("pose_consistency" + ("" if a.split == "test50" else "_" + a.split.split("_", 1)[-1]))
    ids = a.ids or [s.split("/")[-1] for s in (RC / a.split / "ids.txt").read_text().split()]
    rows = []
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(a.jobs) as ex:
        results = ex.map(run_part, ids, [a.split] * len(ids), [a.verbose] * len(ids))
        for i, (p, rs) in enumerate(zip(ids, results)):
            _report(i, len(ids), p, rs)
            rows += rs
    if not rows:
        return
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = summarize(rows)
    (a.out / "summary.md").write_text(md, encoding="utf-8")
    print(md)


def _report(i, n, p, rs):
    if rs:
        b = min((r for r in rs if r["kind"] == "refined"), key=lambda r: r["score"])
        v = next(r for r in rs if r["kind"] == "vggt")
        print(f"[{i + 1}/{n}] {p}: vggt {v['class']} {v['score']:.3f} -> picked {b['class']} {b['score']:.3f}"
              f" (gt {rs[0]['score']:.3f})", flush=True)
    else:
        print(f"[{i + 1}/{n}] {p}: fewer than 2 views, skipped", flush=True)


if __name__ == "__main__":
    main()
