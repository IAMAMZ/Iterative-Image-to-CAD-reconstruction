"""measure_bbox vs GT bounds for several depth sample offsets (u, v)."""
import json, sys
from pathlib import Path
import numpy as np, trimesh
sys.path.insert(0, sys.argv[1])
import layout, view_weights as vw
from rig import cam_K, load_rig_for

def bp(depth, cam, K, du, dv):
    K = np.asarray(K); v, u = np.nonzero(depth > 0); z = depth[v, u].astype(np.float64)
    x = (u + du - K[0, 2]) / K[0, 0] * z; y = -(v + dv - K[1, 2]) / K[1, 1] * z
    P = np.asarray(cam["pose_c2w"], np.float64)
    return np.stack([x, y, -z], 1) @ P[:3, :3].T + P[:3, 3]

root = Path(sys.argv[1]); parts = [l.strip() for l in open(root / "data/fusion360/ablation.txt") if l.strip()]
offs = [(0.5, 0.5), (0.5, 0.875), (0.875, 0.875), (0.625, 0.875), (0.5, 0.75), (0.5, 1.0)]
res = {o: [] for o in offs}
for p in parts:
    t = root / "data/generated/targets/fusion360" / p
    rig = load_rig_for(t); info = json.loads(layout.info(t).read_text())
    c, s = np.array(info["normalization"]["center"]), info["normalization"]["scale"]
    depth = np.load(layout.depth(t)); gt = trimesh.load(t / "gt.stl", force="mesh")
    for o in offs:
        pts = np.concatenate([bp(depth[cm["name"]], cm, cam_K(cm, rig), *o) for cm in rig["cameras"] if cm["name"] in depth.files])
        pts = pts / s + c
        res[o].append(np.r_[pts.min(0) - gt.bounds[0], pts.max(0) - gt.bounds[1]])
for o in offs:
    a = np.array(res[o]); med = np.median(a, 0)
    print(o, "median err lo xyz", np.round(med[:3], 3), "hi xyz", np.round(med[3:], 3),
          "| top z max|err|", round(float(np.abs(a[:, 5]).max()), 3), "| centre z median", round(float(np.median((a[:, 2] + a[:, 5]) / 2)), 3))
