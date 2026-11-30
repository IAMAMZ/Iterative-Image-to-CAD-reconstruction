"""Offline 3D evaluation: how close is a candidate solid to the hidden true shape?

Only the experiment uses this, to score runs afterwards. The agent and the acceptance
rules never see it (at test time there is no 3D model).

    uv run python eval3d.py data/generated/targets/fusion360/<part> runs/<run>/parts/<part>/geo/final

The target dir holds the hidden shape as solid.step (+ solid.stl), from generate_solid.py,
or as gt.stl only (mesh datasets such as Fusion360). The candidate is a generate_solid.py
output rendered with --like <target>, so both are in the same frame.

Fixed-frame metrics (strict: size and position errors count; distances in the target's
normalised frame, i.e. units of its bounding-sphere radius):
  iou3d          volume IoU (exact CAD booleans for STEP targets, mesh booleans otherwise)
  iogt           |cand AND gt| / |gt|, intersection over ground truth (CADCodeVerify)
  chamfer_x1000  symmetric mean nearest-surface distance x1000
  hausdorff      max nearest-surface distance (CADCodeVerify)
  f1             F-score of surface samples at 1% of the bounding diameter (GATOR)
  normal_consistency  mean |cos| between normals of nearest surface samples (GATOR)
cadrille protocol (comparable with cadrille's tables; each mesh bbox-normalised to the
unit cube on its own, so scale errors are forgiven):
  iou3d_cad, cd_cad  (cd = mean squared distances, x1000, as cadrille's evaluate.py)

Mesh IoU uses exact manifold booleans when they work. When they can't give the right
answer on a closed mesh (the boolean refuses a non-manifold edge, pieces overlap each other,
or a piece is an inner void), it falls back to vertical ray casting with a parity inside test
(`ray_overlap`, ~0.002 typical error at RAY_N = 500). `iou_method` records which was used.
A mesh is open only if it has boundary edges (`is_closed`), not merely non-manifold ones.

`failed()` gives the values for a candidate that does not build: overlap scores 0
(CADCodeVerify's convention), distances None (summaries report them over valid ones and
give the compile rate next to them).
"""
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from scipy.spatial import cKDTree

import layout

N_POINTS = 8192          # cadrille protocol
N_SURFACE = 30000        # fixed-frame surface metrics; 8192 is too sparse for F1 at 1%
                         # (GT vs itself scores F1 ~0.9-0.95 with 8192, 1.0 with 30000)
F1_FRACTION = 0.01
RAY_N = 500              # ray-cast columns along the longer xy side of the joint bbox


def load_step(path: Path) -> cq.Shape:
    return cq.importers.importStep(str(path)).val()


def iou3d(a: cq.Shape, b: cq.Shape):
    """Volume IoU via OCC booleans; None if the boolean fails."""
    try:
        inter = a.intersect(b).Volume()
    except Exception:
        return None
    va, vb = a.Volume(), b.Volume()
    union = va + vb - inter
    return float(inter / union) if union > 0 else None


def mesh_overlap(gt: trimesh.Trimesh, cand: trimesh.Trimesh):
    """(intersection volume, gt volume, candidate volume) by mesh booleans (manifold),
    per connected piece as cadrille does; None if the boolean fails."""
    try:
        inter = 0.0
        for a in gt.split(only_watertight=False):
            for b in cand.split(only_watertight=False):
                x = a.intersection(b, engine="manifold")
                inter += x.volume if x is not None and len(x.faces) else 0.0
        vg = sum(abs(m.volume) for m in gt.split(only_watertight=False))
        vc = sum(abs(m.volume) for m in cand.split(only_watertight=False))
        return float(inter), float(vg), float(vc)
    except Exception:
        return None


# ------------------------------------------------------------------ closed meshes, ray IoU
def boundary_edges(mesh: trimesh.Trimesh) -> int:
    """Edges used by an odd number of faces. 0 for a closed surface, including one whose
    edges are shared by 4 faces where the solid touches itself along a line."""
    e = np.sort(np.asarray(mesh.edges), axis=1)
    if not len(e):
        return 0
    _, counts = np.unique(e, axis=0, return_counts=True)
    return int((counts % 2 == 1).sum())


def is_closed(mesh: trimesh.Trimesh) -> bool:
    return len(mesh.faces) > 0 and boundary_edges(mesh) == 0


def _crossings(mesh, xs, ys):
    """{column index: z values where the vertical line at (xs[i], ys[j]) crosses the
    surface}, column index i * len(ys) + j."""
    out = defaultdict(list)
    x0, dx, y0, dy = xs[0], xs[1] - xs[0], ys[0], ys[1] - ys[0]
    for a, b, c in mesh.triangles:
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12:
            continue                                   # vertical facet: no crossing
        lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
        i0, i1 = max(int(np.ceil((lo[0] - x0) / dx)), 0), min(int(np.floor((hi[0] - x0) / dx)), len(xs) - 1)
        j0, j1 = max(int(np.ceil((lo[1] - y0) / dy)), 0), min(int(np.floor((hi[1] - y0) / dy)), len(ys) - 1)
        if i1 < i0 or j1 < j0:
            continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px, py = xs[I].ravel(), ys[J].ravel()
        w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d
        w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
        w0 = 1 - w1 - w2
        ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if ok.any():
            z = w0[ok] * a[2] + w1[ok] * b[2] + w2[ok] * c[2]
            for k, zz in zip(I.ravel()[ok] * len(ys) + J.ravel()[ok], z):
                out[int(k)].append(float(zz))
    return out


def _intervals(zs):
    """Sorted crossings -> inside intervals by parity; None if the count is odd."""
    zs = np.sort(np.asarray(zs, float))
    if len(zs) > 1:
        zs = zs[np.r_[True, np.diff(zs) > 1e-9]]       # a line through a shared edge
    return None if len(zs) % 2 else zs.reshape(-1, 2)


def _union(ivs):
    out = []
    for a, b in sorted((a, b) for iv in ivs for a, b in iv):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _subtract(A, B):
    """Intervals A minus intervals B (both sorted, disjoint)."""
    out = []
    for a, b in A:
        cur = a
        for c, d in B:
            if d <= cur or c >= b:
                continue
            if c > cur:
                out.append([cur, c])
            cur = max(cur, d)
        if cur < b:
            out.append([cur, b])
    return out


def _length(A):
    return float(sum(b - a for a, b in A))


def _inter_len(A, B):
    i = j = 0
    s = 0.0
    while i < len(A) and j < len(B):
        lo, hi = max(A[i][0], B[j][0]), min(A[i][1], B[j][1])
        if hi > lo:
            s += hi - lo
        if A[i][1] < B[j][1]:
            i += 1
        else:
            j += 1
    return s


def _occupancy(mesh, xs, ys):
    """{column: inside intervals}: outward pieces unioned, inward-facing pieces (inner voids,
    negative volume) subtracted. -> (columns, number of odd columns skipped)."""
    pos, neg, bad = [], [], 0
    for piece in mesh.split(only_watertight=False):
        (neg if piece.volume < 0 else pos).append(_crossings(piece, xs, ys))
    cols = {}
    for k in set().union(*(set(c) for c in pos + neg)):
        side = []
        for group in (pos, neg):
            ivs = []
            for c in group:
                if k in c:
                    iv = _intervals(c[k])
                    if iv is None:
                        bad += 1
                    else:
                        ivs.append(iv)
            side.append(_union(ivs))
        cols[k] = _subtract(*side)
    return cols, bad


def _grid(lo, hi, n, seed):
    step = float((hi[:2] - lo[:2]).max()) / n
    off = np.random.default_rng(seed).uniform(0.1, 0.9, 2) * step    # miss edges exactly
    return np.arange(lo[0] + off[0], hi[0], step), np.arange(lo[1] + off[1], hi[1], step), step


def ray_overlap(gt, cand, n=RAY_N, seed=0):
    """(intersection volume, gt volume, candidate volume) by vertical ray casting on one
    shared grid. Needs closed meshes; manifold edges are not required."""
    lo = np.minimum(gt.bounds[0], cand.bounds[0])
    hi = np.maximum(gt.bounds[1], cand.bounds[1])
    xs, ys, step = _grid(lo, hi, n, seed)
    if len(xs) < 2 or len(ys) < 2:
        return None
    A, _ = _occupancy(gt, xs, ys)
    B, _ = _occupancy(cand, xs, ys)
    cell = step * step
    vi = sum(_inter_len(A[k], B[k]) for k in set(A) & set(B))
    return (vi * cell, sum(map(_length, A.values())) * cell, sum(map(_length, B.values())) * cell)


def needs_ray(mesh, tol=1e-3) -> bool:
    """True when per-piece mesh booleans would be wrong for this closed mesh: a piece is an
    inner void, or two pieces overlap (their volumes would be counted twice)."""
    pieces = mesh.split(only_watertight=False)
    if len(pieces) < 2:
        return False
    if any(p.volume < 0 for p in pieces):
        return True
    b = np.array([p.bounds for p in pieces])
    touching = any(np.all(b[i, 0] < b[j, 1]) and np.all(b[j, 0] < b[i, 1])
                   for i in range(len(b)) for j in range(i + 1, len(b)))
    if not touching:
        return False
    xs, ys, step = _grid(mesh.bounds[0], mesh.bounds[1], RAY_N, 0)
    union = sum(map(_length, _occupancy(mesh, xs, ys)[0].values())) * step * step
    total = sum(abs(p.volume) for p in pieces)
    return total > union * (1 + tol)


@lru_cache(maxsize=64)
def _gt_needs_ray(path: str, mtime: float) -> bool:
    return needs_ray(trimesh.load(path, force="mesh"))


def overlap(gt, cand, gt_path=None):
    """-> ((intersection, gt volume, candidate volume) or None, method). Exact booleans when
    they are right; ray casting when both meshes are closed and booleans fail or would
    double-count; None if either mesh is open (rule (a) downstream)."""
    if gt_path is not None:
        gt_ray = _gt_needs_ray(str(gt_path), Path(gt_path).stat().st_mtime)
    else:
        gt_ray = needs_ray(gt)
    ov = None if gt_ray else mesh_overlap(gt, cand)
    if ov is not None and not needs_ray(cand):
        return ov, "exact"
    if is_closed(gt) and is_closed(cand):
        r = ray_overlap(gt, cand)
        if r is not None:
            return r, "ray"
    return None, "none"


def _iou(ov):
    if ov is None:
        return None
    inter, vg, vc = ov
    return inter / (vg + vc - inter) if vg + vc - inter > 0 else None


def _samples(mesh, n, seed):
    pts, face = trimesh.sample.sample_surface(mesh, n, seed=seed)
    return pts, mesh.face_normals[face]


def surface_metrics(gt, cand, scale: float, n=N_SURFACE, seed=0):
    """Chamfer x1000, Hausdorff, F1 and normal consistency in units of 1/scale."""
    pg, ng = _samples(gt, n, seed)
    pc, nc = _samples(cand, n, seed + 1)
    pg, pc = pg * scale, pc * scale
    d_gc, i_gc = cKDTree(pc).query(pg)
    d_cg, i_cg = cKDTree(pg).query(pc)
    diam = float(np.linalg.norm(gt.extents)) * scale
    tau = F1_FRACTION * diam
    prec, rec = float((d_cg < tau).mean()), float((d_gc < tau).mean())
    nc_val = 0.5 * (np.abs((ng * nc[i_gc]).sum(1)).mean() + np.abs((nc * ng[i_cg]).sum(1)).mean())
    return {"chamfer_x1000": float((d_gc.mean() + d_cg.mean()) / 2 * 1000),
            "hausdorff": float(max(d_gc.max(), d_cg.max())),
            "f1": 2 * prec * rec / (prec + rec) if prec + rec > 0 else 0.0,
            "normal_consistency": float(nc_val)}


def unit_cube(mesh):
    """cadrille's normalisation: bbox centre to 0.5, longest side 1."""
    m = mesh.copy()
    m.apply_translation(-(m.bounds[0] + m.bounds[1]) / 2)
    m.apply_scale(1.0 / m.extents.max())
    m.apply_translation([0.5, 0.5, 0.5])
    return m


def cadrille_protocol(gt, cand, n=N_POINTS, seed=0):
    g, c = unit_cube(gt), unit_cube(cand)
    a = trimesh.sample.sample_surface(g, n, seed=seed)[0]
    b = trimesh.sample.sample_surface(c, n, seed=seed + 1)[0]
    d1, d2 = cKDTree(a).query(b)[0], cKDTree(b).query(a)[0]
    ov, _ = overlap(g, c)
    return {"iou3d_cad": _iou(ov), "cd_cad": float((np.mean(d1 ** 2) + np.mean(d2 ** 2)) * 1000)}


def evaluate(target_dir: Path, cand_dir: Path) -> dict:
    target_dir, cand_dir = Path(target_dir), Path(cand_dir)
    scale = json.loads(layout.info(target_dir).read_text())["normalization"]["scale"]
    gt_mesh_path = target_dir / "gt.stl"
    if not gt_mesh_path.exists():
        gt_mesh_path = target_dir / "solid.stl"
    mt = trimesh.load(gt_mesh_path, force="mesh")
    mc = trimesh.load(cand_dir / "solid.stl", force="mesh")
    out = {}
    if (target_dir / "solid.step").exists():          # exact CAD booleans
        t, c = load_step(target_dir / "solid.step"), load_step(cand_dir / "solid.step")
        out["iou3d"] = iou3d(t, c)
        try:
            out["iogt"] = float(t.intersect(c).Volume() / t.Volume())
        except Exception:
            out["iogt"] = None
        out["iou_method"] = "exact_cad"
    else:                                             # mesh ground truth
        ov, out["iou_method"] = overlap(mt, mc, gt_mesh_path)
        out["iou3d"] = _iou(ov)
        out["iogt"] = ov[0] / ov[1] if ov is not None and ov[1] > 0 else None
    out.update(surface_metrics(mt, mc, scale))
    out.update(cadrille_protocol(mt, mc))
    return out


def properties(mesh: trimesh.Trimesh) -> dict:
    """Geometric properties of a solid, as CADCodeVerify's geometric-solver feedback lists
    them. Uses the true shape when applied to the GT -> only for the gsolver* upper bound."""
    pieces = mesh.split(only_watertight=False)
    ext = mesh.extents
    return {"size_x": float(ext[0]), "size_y": float(ext[1]), "size_z": float(ext[2]),
            "volume": float(abs(mesh.volume)), "surface_area": float(mesh.area),
            "pieces": int(len(pieces)),
            # genus per piece from Euler characteristic: through-holes/handles
            "through_holes": int(sum(max(0, round((2 - p.euler_number) / 2)) for p in pieces)),
            "centroid_x": float(mesh.centroid[0]), "centroid_y": float(mesh.centroid[1]),
            "centroid_z": float(mesh.centroid[2])}


def failed() -> dict:
    """Scores for a program that never built: overlap 0, distances undefined."""
    return {"iou3d": 0.0, "iogt": 0.0, "chamfer_x1000": None, "hausdorff": None,
            "f1": 0.0, "normal_consistency": 0.0, "iou3d_cad": 0.0, "cd_cad": None}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", type=Path)
    ap.add_argument("candidate", type=Path)
    args = ap.parse_args()
    print(json.dumps(evaluate(args.target, args.candidate), indent=2))


if __name__ == "__main__":
    main()
