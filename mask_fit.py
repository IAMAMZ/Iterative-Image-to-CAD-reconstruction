"""Fit a built candidate to the target's silhouettes: per-axis scale about its bounding-box
centre plus a move, chosen to maximise the mean silhouette IoU over the target's cameras.

Used by refine.py --mask-fit after round 0 and after every kept edit. Needs only the target's
masks and cameras (no depth, no GT), so it also works when the target's depth is missing or
only right up to a distance (predicted depth).

The result is written back as a program, not as a mesh: the scale becomes a marked block at the
end of the program (so the agent sees it and can fold the factors into its dimensions), and the
move becomes the new build centre (refine.build places every solid's bounding-box centre there
with generate_solid.py --center-at, which would undo a move written into the program).

    python mask_fit.py <target dir> <candidate dir>        # fit one built candidate, print it
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.optimize import minimize

import layout
from compare import load_views
from cq_render import CQRenderer
from rig import cam_K, load_rig_for, render_rig

FIT_RES = 128            # longest side of the low-res silhouettes the search renders
SCALE_BOUNDS = (0.6, 1.6)
BEGIN = "# --- mask fit (refine.py --mask-fit)"
END = "# --- end mask fit"


def low_res_rig(rig: dict, res=FIT_RES) -> tuple[dict, float]:
    f = res / max(rig["width"], rig["height"])
    w, h = max(8, round(rig["width"] * f)), max(8, round(rig["height"] * f))
    out = dict(rig, width=w, height=h, cameras=[])
    for c in rig["cameras"]:
        c = dict(c)
        if "K" in c or "K" in rig:
            K = np.array(cam_K(c, rig), float)
            K[0, 0] *= w / rig["width"]
            K[1, 1] *= h / rig["height"]
            K[0, 2] = (K[0, 2] + 0.5) * w / rig["width"] - 0.5
            K[1, 2] = (K[1, 2] + 0.5) * h / rig["height"] - 0.5
            c["K"] = K.tolist()
        out["cameras"].append(c)
    return out, f


def _down(mask: np.ndarray, w: int, h: int) -> np.ndarray:
    im = Image.fromarray(mask.astype(np.uint8) * 255).resize((w, h), Image.BOX)
    return np.asarray(im) > 127


def fit(target_dir: Path, cand_dir: Path, views=None, res=FIT_RES, bounds=SCALE_BOUNDS,
        weights=None) -> dict:
    """-> {"scale": [sx, sy, sz], "move": [dx, dy, dz] (target units), "centre": bbox centre
    before, "iou_before", "iou_after" (low-res mean silhouette IoU), "evals"}"""
    info = json.loads(layout.info(target_dir).read_text())
    norm = info["normalization"]
    ncen, nsc = np.asarray(norm["center"], float), float(norm["scale"])
    rig = load_rig_for(target_dir)
    lr, _ = low_res_rig(rig, res)
    names = [c["name"] for c in lr["cameras"]]
    tviews, _ = load_views(target_dir)
    names = [n for n in names if n in tviews and (views is None or n in views)]
    lr["cameras"] = [c for c in lr["cameras"] if c["name"] in names]
    tm = {n: _down(tviews[n][0], lr["width"], lr["height"]) for n in names}
    w = np.array([1.0 if not weights else float(weights.get(n, 1.0)) for n in names])
    w = w / w.sum()

    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V0 = np.asarray(mesh.vertices, float)
    c = (V0.min(0) + V0.max(0)) / 2
    lo_s, hi_s = np.log(bounds[0]), np.log(bounds[1])
    span = float(np.max(V0.max(0) - V0.min(0)))
    evals = [0]

    with CQRenderer(lr["width"], lr["height"]) as r:
        def iou_of(p):
            s = np.exp(np.clip(p[:3], lo_s, hi_s))
            v = (V0 - c) * s + c + p[3:] * span
            m = trimesh.Trimesh((v - ncen) * nsc, mesh.faces, process=False)
            out = render_rig(r, m, lr)
            ious = []
            for n in names:
                a, b = tm[n], out[n][2]
                u = (a | b).sum()
                ious.append((a & b).sum() / u if u else 1.0)
            evals[0] += 1
            return float(np.dot(w, ious))

        def loss(p):                      # stay inside the scale bounds
            pen = np.sum(np.clip(p[:3] - hi_s, 0, None) + np.clip(lo_s - p[:3], 0, None))
            return -iou_of(p) + 10 * pen

        before = iou_of(np.zeros(6))
        # 0) coarse search over one overall scale (a program built several times too big or
        #    too small covers the whole image or nothing, where the local search is blind)
        grid = np.log(np.geomspace(max(bounds[0], 0.03), min(bounds[1], 2.0), 25))
        coarse = {g: iou_of(np.r_[g, g, g, 0, 0, 0]) for g in np.r_[grid, 0.0]}
        g0 = max(coarse, key=coarse.get)
        q0 = np.r_[g0, 0, 0, 0]
        # 1) one scale + move, 2) per-axis scale + move from there
        u = minimize(lambda q: loss(np.r_[q[0], q[0], q[0], q[1:]]), q0,
                     method="Nelder-Mead",
                     options={"xatol": 2e-3, "fatol": 1e-4, "maxfev": 250,
                              "initial_simplex": np.vstack([q0, q0 + np.diag([0.15, 0.08, 0.08, 0.08])])})
        p0 = np.r_[u.x[0], u.x[0], u.x[0], u.x[1:]]
        full = minimize(loss, p0, method="Nelder-Mead",
                        options={"xatol": 2e-3, "fatol": 1e-4, "maxfev": 500,
                                 "initial_simplex": np.vstack([p0, p0 + np.diag([0.1] * 3 + [0.04] * 3)])})
        best = full.x if -full.fun >= -u.fun else p0
        after = iou_of(best)
    s = np.exp(np.clip(best[:3], lo_s, hi_s))
    return {"scale": [round(float(x), 4) for x in s],
            "move": [round(float(x), 3) for x in best[3:] * span],
            "centre": [round(float(x), 3) for x in c],
            "iou_before": round(before, 4), "iou_after": round(after, 4), "evals": evals[0],
            "fit_res": [lr["width"], lr["height"]]}


def hull_bbox(target_dir: Path, rig: dict | None = None, n=128, extent=1.6):
    """Bounding box (target units) of the silhouettes' visual hull: the voxels of a cube
    (+-extent in the normalised frame) that project inside every view's mask. Needs only the
    masks and the cameras, no depth. Few or similar views leave it too big (it is an outer
    bound), which the round-0 --mask-fit then shrinks. -> (lo, hi)"""
    rig = rig or load_rig_for(target_dir)
    info = json.loads(layout.info(target_dir).read_text())
    ncen, nsc = np.asarray(info["normalization"]["center"], float), float(info["normalization"]["scale"])
    tviews, _ = load_views(target_dir)
    g = np.linspace(-extent, extent, n)
    P = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    keep = np.ones(len(P), bool)
    for c in rig["cameras"]:
        if c["name"] not in tviews:
            continue
        mask = tviews[c["name"]][0]
        H, W = mask.shape
        K = np.asarray(cam_K(c, rig), float)
        T = np.asarray(c["pose_c2w"], float)
        pc = (P - T[:3, 3]) @ T[:3, :3]                 # OpenGL camera: looks along -z
        z = -pc[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            u = np.floor(K[0, 0] * pc[:, 0] / z + K[0, 2])
            r = np.floor(K[1, 2] - K[1, 1] * pc[:, 1] / z)
        ok = (z > 0) & (u >= 0) & (u < W) & (r >= 0) & (r < H)
        inside = np.zeros(len(P), bool)
        inside[ok] = mask[r[ok].astype(int), u[ok].astype(int)]
        keep &= inside
    if not keep.any():
        raise ValueError("the silhouettes' visual hull is empty (cameras and masks disagree)")
    Q = P[keep] / nsc + ncen
    return Q.min(0), Q.max(0)


# ------------------------------------------------------------------ program rewrite
_BLOCK = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)
_SCALE = re.compile(r"_mask_fit_scale\s*=\s*\(\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)\s*\)")


def current_scale(src: str):
    """The factors of an existing mask-fit block (None if there is none or it was edited)."""
    m = _BLOCK.search(src)
    if not m:
        return None
    s = _SCALE.search(m.group(0))
    return tuple(float(x) for x in s.groups()) if s else None


def apply_scale(src: str, scale, note: str) -> str:
    """Program with its mask-fit block set to scale x the previous block's factors (if any).
    The block scales the final solid about the origin; the build re-centres it anyway."""
    prev = current_scale(src)
    total = [round(a * b, 4) for a, b in zip(prev or (1, 1, 1), scale)]
    base = _BLOCK.sub("", src).rstrip() + "\n"
    if all(abs(t - 1) < 1e-3 for t in total):
        return base
    block = (f"\n{BEGIN}: {note}\n"
             "# The finished solid, scaled per axis (X, Y, Z) to best match the photo silhouettes.\n"
             "# Fold these factors into your dimensions (and delete this block), or keep it.\n"
             "import cadquery as _cq\n"
             f"_mask_fit_scale = ({total[0]}, {total[1]}, {total[2]})\n"
             "_sx, _sy, _sz = _mask_fit_scale\n"
             "_mask_fit_solid = result.val() if isinstance(result, _cq.Workplane) else result\n"
             "result = _cq.Workplane().add(_mask_fit_solid.transformGeometry(_cq.Matrix([\n"
             "    [_sx, 0, 0, 0], [0, _sy, 0, 0], [0, 0, _sz, 0]])))\n"
             f"{END}\n")
    return base + block


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", type=Path)
    ap.add_argument("candidate", type=Path, help="a built candidate (solid.stl)")
    ap.add_argument("--res", type=int, default=FIT_RES)
    args = ap.parse_args()
    print(json.dumps(fit(args.target, args.candidate, res=args.res), indent=1))


if __name__ == "__main__":
    sys.exit(main())
