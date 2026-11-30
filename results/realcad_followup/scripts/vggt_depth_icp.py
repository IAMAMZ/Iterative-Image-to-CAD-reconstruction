"""Best-case VGGT depth error: fuse every view's VGGT depth into points (VGGT cameras), align
the GT to them as well as possible (similarity ICP, starting from the camera alignment), then
measure each point's distance to the GT surface, per view. Normalised units (unit bounding
sphere), the units of the gate's depth cap (0.1). Read-only. args: repo out_json"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

from scipy.spatial import cKDTree  # noqa: E402

import layout  # noqa: E402
from rig import cam_K, load_rig_for, normalize  # noqa: E402
from view_weights import backproject  # noqa: E402

T = repo / "data/generated/targets/realcad_test50"
parts = [l.strip() for l in (repo / "data/realcad/test50_eval.txt").read_text().split() if l.strip()]
cls = {r["part"]: r["cam_class"] for r in csv.DictReader(open(repo / "results/realcad/realcad_eval.csv"))
       if r["config"].startswith("rc_img")}
rng = np.random.default_rng(0)
out = []
for p in parts:
    t = T / p
    if not (t / "gt.stl").exists():
        continue
    info = json.loads(layout.info(t).read_text())
    rig = load_rig_for(t)
    gt, _, _ = normalize(trimesh.load(t / "gt.stl", force="mesh"),
                         info["normalization"]["center"], info["normalization"]["scale"])
    depth = np.load(layout.depth(t))
    pts, owner = [], []
    for c in rig["cameras"]:
        if c["name"] not in depth.files:
            continue
        q = backproject(depth[c["name"]].astype(np.float64), c, cam_K(c, rig))
        if len(q) > 3000:
            q = q[rng.choice(len(q), 3000, replace=False)]
        pts.append(q); owner += [c["name"]] * len(q)
    if not pts:
        continue
    P = np.concatenate(pts); owner = np.array(owner)
    surf = gt.sample(100000)          # dense surface samples: KD-tree distance ~ to the mesh
    tree = cKDTree(surf)
    def resid(points):
        return tree.query(points)[0]
    before = resid(P)
    def icp(P0, lo=0.5, hi=2.0, iters=30):
        """similarity ICP (Umeyama per step, trimmed 90%), total scale clamped to [lo, hi]."""
        Q, s = P0.copy(), 1.0
        for _ in range(iters):
            d, i = tree.query(Q)
            keep = d <= np.percentile(d, 90)
            A, B = Q[keep], surf[i[keep]]
            ma, mb = A.mean(0), B.mean(0)
            U, S, Vt = np.linalg.svd((B - mb).T @ (A - ma))
            D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
            R = U @ D @ Vt
            k = float((S * np.diag(D)).sum() / ((A - ma) ** 2).sum())
            k = float(np.clip(s * k, lo, hi) / s)
            Q = k * (Q - ma) @ R.T + mb
            s *= k
        return Q, s
    Q, s = icp(P)
    after = resid(Q)
    solo = {}
    for v in set(owner):                       # each view fitted on its own
        Qv, _ = icp(P[owner == v])
        solo[v] = float(np.median(resid(Qv)))
    rec = {"part": p, "cam_class": cls.get(p, "?"), "n_views": len(pts), "icp_scale": s,
           "median_before": float(np.median(before)), "median_after": float(np.median(after)),
           "p90_after": float(np.percentile(after, 90)),
           "share_within_cap_after": float((after <= 0.1).mean()),
           "per_view_median_after": {v: float(np.median(after[owner == v])) for v in set(owner)},
           "solo_view_median": solo, "solo_median": float(np.median(list(solo.values())))}
    out.append(rec)
    print(p, rec["cam_class"], "median dist before", round(rec["median_before"], 3),
          "after ICP", round(rec["median_after"], 3), "p90", round(rec["p90_after"], 3), flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
by = defaultdict(list)
for r in out:
    by[r["cam_class"]].append(r); by["ALL"].append(r)
print("\nclass | parts | all views fused: median dist | p90 | each view alone: median dist")
for c in sorted(by):
    rs = by[c]
    print(f"{c} | {len(rs)} | {np.median([r['median_after'] for r in rs]):.4f} | "
          f"{np.median([r['p90_after'] for r in rs]):.4f} | {np.median([r['solo_median'] for r in rs]):.4f}")
