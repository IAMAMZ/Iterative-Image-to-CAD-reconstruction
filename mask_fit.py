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
SUPERSAMPLE = 2          # candidate rendered at 2 x FIT_RES, then box-filtered like the target
RESTARTS = 2             # Nelder-Mead restarts from the best point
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
            K[0, 2] *= w / rig["width"]     # pixel-edge convention (cx = W/2 at image centre)
            K[1, 2] *= h / rig["height"]
            c["K"] = K.tolist()
        out["cameras"].append(c)
    return out, f


def _down(mask: np.ndarray, w: int, h: int) -> np.ndarray:
    im = Image.fromarray(mask.astype(np.uint8) * 255).resize((w, h), Image.BOX)
    return np.asarray(im) > 127


def fit(target_dir: Path, cand_dir: Path, views=None, res=FIT_RES, bounds=SCALE_BOUNDS,
        weights=None, supersample=SUPERSAMPLE) -> dict:
    """-> {"scale": [sx, sy, sz], "move": [dx, dy, dz] (target units), "centre": bbox centre
    before, "iou_before", "iou_after" (low-res mean silhouette IoU), "evals"}

    The target masks are box-filtered down to `res`; the candidate is rendered at
    `supersample` x `res` and box-filtered the same way, so the two silhouettes are made alike
    (a candidate rasterised straight at `res` is biased at the edges, and on a 40 x 20 x 10
    plate that bias alone fitted the thickness 5 % too large). The search moves each face of
    the candidate's bounding box (6 numbers) rather than a scale and a centre per axis: seen
    from above, "thicker and lower" is one face moving, which a scale+centre simplex only
    finds along a narrow valley (it stopped at 13 % too thick on the same plate)."""
    info = json.loads(layout.info(target_dir).read_text())
    norm = info["normalization"]
    ncen, nsc = np.asarray(norm["center"], float), float(norm["scale"])
    rig = load_rig_for(target_dir)
    lr, _ = low_res_rig(rig, res)
    sr, _ = low_res_rig(rig, res * supersample)
    names = [c["name"] for c in lr["cameras"]]
    tviews, _ = load_views(target_dir)
    names = [n for n in names if n in tviews and (views is None or n in views)]
    lr["cameras"] = [c for c in lr["cameras"] if c["name"] in names]
    sr["cameras"] = [c for c in sr["cameras"] if c["name"] in names]
    tm = {n: _down(tviews[n][0], lr["width"], lr["height"]) for n in names}
    w = np.array([1.0 if not weights else float(weights.get(n, 1.0)) for n in names])
    if not np.isfinite(w).all() or w.sum() <= 0:   # no trusted view: plain mean, as the gate
        w = np.ones(len(names))                    # does (geo_check.weighted_means)
    w = w / w.sum()

    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V0 = np.asarray(mesh.vertices, float)
    lo0, hi0 = V0.min(0), V0.max(0)
    c = (lo0 + hi0) / 2
    span = float(np.max(hi0 - lo0))
    ext = np.maximum(hi0 - lo0, 1e-6 * span)      # a flat solid keeps a usable extent
    lo_s, hi_s = np.log(bounds[0]), np.log(bounds[1])
    evals = [0]

    def placement(q):
        """q = moves of the box's low (q[:3]) and high (q[3:]) faces, in units of span ->
        (per-axis scale about c, new bbox centre)."""
        lo, hi = lo0 + q[:3] * span, hi0 + q[3:] * span
        return (hi - lo) / ext, (lo + hi) / 2

    with CQRenderer(sr["width"], sr["height"]) as r:
        def iou_of(s, centre):
            v = (V0 - c) * s + centre
            m = trimesh.Trimesh((v - ncen) * nsc, mesh.faces, process=False)
            out = render_rig(r, m, sr, depth_only=True)   # masks only: ~3x faster, same masks
            ious = []
            for n in names:
                a = tm[n]
                b = out[n][2] if supersample == 1 else _down(out[n][2], lr["width"], lr["height"])
                u = (a | b).sum()
                ious.append((a & b).sum() / u if u else 1.0)
            evals[0] += 1
            return float(np.dot(w, ious))

        def loss(q):                      # stay inside the scale bounds (and never invert)
            s, centre = placement(q)
            if np.any(s <= 0):
                return 10.0 + float(np.sum(np.clip(-s, 0, None)))
            ls = np.log(s)
            pen = np.sum(np.clip(ls - hi_s, 0, None) + np.clip(lo_s - ls, 0, None))
            return -iou_of(np.exp(np.clip(ls, lo_s, hi_s)), centre) + 10 * pen

        before = iou_of(np.ones(3), c)
        # 0) coarse search over one overall scale (a program built several times too big or
        #    too small covers the whole image or nothing, where the local search is blind)
        grid = np.geomspace(max(bounds[0], 0.02), min(bounds[1], 2.0), 30)
        coarse = {g: iou_of(np.full(3, g), c) for g in np.r_[grid, 1.0]}
        g0 = max(coarse, key=coarse.get)
        q0 = np.r_[-(g0 - 1) * ext / 2, (g0 - 1) * ext / 2] / span   # g0 about the centre
        # 1) all six faces from there, 2) restarts from the best point (the simplex shrinks
        #    early on these piecewise-flat IoU surfaces)
        u = minimize(loss, q0, method="Nelder-Mead",
                     options={"xatol": 1e-3, "fatol": 1e-5, "maxfev": 600,
                              "initial_simplex": np.vstack([q0, q0 + np.diag([0.04] * 6)])})
        best, fbest = u.x, u.fun
        for _ in range(RESTARTS):
            rr = minimize(loss, best, method="Nelder-Mead",
                          options={"xatol": 1e-3, "fatol": 1e-5, "maxfev": 300,
                                   "initial_simplex": np.vstack([best, best + np.diag([0.015] * 6)])})
            if rr.fun >= fbest - 1e-5:
                break
            best, fbest = rr.x, rr.fun
        s, centre = placement(best)
        if fbest > -before:               # never return something worse than no fit
            s, centre = np.ones(3), c
        s = np.exp(np.clip(np.log(s), lo_s, hi_s))
        after = iou_of(s, centre)
    return {"scale": [round(float(x), 4) for x in s],
            "move": [round(float(x), 3) for x in centre - c],
            "centre": [round(float(x), 3) for x in c],
            "iou_before": round(before, 4), "iou_after": round(after, 4), "evals": evals[0],
            "fit_res": [lr["width"], lr["height"]], "supersample": supersample}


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
             "# Keep this block untouched, OR multiply your X, Y, Z dimensions by these factors and delete it.\n"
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
