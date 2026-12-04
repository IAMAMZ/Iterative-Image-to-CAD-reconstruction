"""Camera-free evidence and keep decision for refine.py --camfree.

GT-free cameras are often wrong; then everything the loop renders "through the cameras" (the program next
to each photo, the silhouette residuals, the keep decision) blames the shape for the camera's error.
Here every view gets its own pose of the candidate (rotation, translation, zoom), fitted to that view's
SAM mask; the views share only the shape. Offline (results/camfit_rescore) this score made the right
keep/reject call on 73% of edits with consistency-picked cameras (the camera gate: 52%).

repose(target, cand):  fits the per-view poses, then RE-RENDERS the candidate's views (renders/, depth.npz)
  at those poses, so refine.py's own images, residual grids, zoom and residual table show the program
  where it best matches each photo. The free score (mean silhouette IoU at the free poses) and the poses
  go to <cand>/internal/camfree.json. Depth in these renders is not in the target's units (the zoom
  rescales it), so --camfree runs use silhouettes only.

    python camfree.py <target dir> <candidate dir>      # repose one built candidate, print its score
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw
from scipy.optimize import minimize

import layout
from rig import cam_K, load_rig_for

COARSE, FINE, FINAL = 96, 160, 320     # silhouette sizes (px): start search, polish, final score
FILE = "camfree.json"
MIN_ELEV = 5.0       # deg, the IMAGES only: posed cameras look from above the part's XY plane (photos of a
                     # part on a table, programs built Z-up); a flat part's outline is the same from below,
                     # and a render of its underside next to a photo of its top would mislead the agent


# ----------------------------------------------------------------- geometry
def rotvec(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def log_rot(R):
    ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if ang < 1e-9:
        return np.zeros(3)
    if np.pi - ang < 1e-6:
        w, v = np.linalg.eigh((R + np.eye(3)) / 2)
        return v[:, np.argmax(w)] * np.pi
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    return ax * ang


def _rot24():
    out = []
    for perm in ([0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]):
        for sg in np.array(np.meshgrid([1, -1], [1, -1], [1, -1])).T.reshape(-1, 3):
            R = np.zeros((3, 3))
            R[range(3), perm] = sg
            if np.linalg.det(R) > 0:
                out.append(R)
    return out


R24 = _rot24()


def place(V, x, c0):
    """x[:7] = (rotation vector, move, log scale): rotate and scale about the part's centre c0, then move"""
    return (V - c0) @ (np.exp(x[6]) * rotvec(x[:3])).T + c0 + x[3:6]


RASTER = "fast"     # "fast": vectorised scanline fill of the camera-facing triangles; "pil": one PIL polygon per
                    # triangle (the original; 3-4x slower, the two differ only on edge pixels)


def raster(u, v, F, size):
    """union of 2D triangles (vertex pixel coords u, v; faces F) -> bool size x size, pixel centres at +0.5"""
    P = np.stack([u, v], 1)[F]                        # (n, 3, 2)
    ys = P[:, :, 1]
    y0 = np.clip(np.ceil(ys.min(1) - 0.5), 0, size).astype(int)
    y1 = np.clip(np.floor(ys.max(1) - 0.5), -1, size - 1).astype(int)
    h = y1 - y0 + 1
    ok = h > 0
    P, y0, h = P[ok], y0[ok], h[ok]
    if not len(P):
        return np.zeros((size, size), bool)
    tri = np.repeat(np.arange(len(P)), h)
    row = np.arange(h.sum()) - np.repeat(np.cumsum(h) - h, h) + np.repeat(y0, h)
    yc = row + 0.5
    xs = np.full((len(tri), 3), np.nan)
    for k in range(3):                                # the 3 edges
        a, b = P[tri, k], P[tri, (k + 1) % 3]
        dy = b[:, 1] - a[:, 1]
        t = (yc - a[:, 1]) / np.where(dy == 0, np.nan, dy)
        hit = (t >= 0) & (t <= 1)
        xs[hit, k] = (a[:, 0] + t * (b[:, 0] - a[:, 0]))[hit]
    xl = np.nanmin(xs, 1)
    xr = np.nanmax(xs, 1)
    good = np.isfinite(xl)
    l = np.clip(np.ceil(xl[good] - 0.5), 0, size).astype(int)
    r = np.clip(np.floor(xr[good] - 0.5), -1, size - 1).astype(int)
    rw = row[good]
    keep = r >= l
    W = size + 1
    diff = (np.bincount(rw[keep] * W + l[keep], minlength=size * W)
            - np.bincount(rw[keep] * W + r[keep] + 1, minlength=size * W)).reshape(size, W)
    return np.cumsum(diff[:, :size], 1) > 0



def sil(V, F, c2w, K, size, src):
    """exact silhouette of mesh (V in the normalised world) through an OpenGL camera, size x size px"""
    if RASTER == "fast":
        return sil_fast(V, F, c2w, K, size, src)
    return sil_pil(V, F, c2w, K, size, src)


def sil_fast(V, F, c2w, K, size, src):
    f = size / src
    Xc = (V - c2w[:3, 3]) @ c2w[:3, :3]
    z = -Xc[:, 2]
    if (z <= 1e-6).all():
        return np.zeros((size, size), bool)
    zs = np.where(z > 1e-6, z, np.nan)
    u = f * (K[0][0] * Xc[:, 0] / zs + K[0][2])
    v = f * (-K[1][1] * Xc[:, 1] / zs + K[1][2])
    Fv = F[(z[F] > 1e-6).all(1)]
    # a closed solid: the triangles facing the camera already cover the outline (outward winding, image v down)
    a, b, c = (np.stack([u, v], 1)[Fv[:, k]] for k in range(3))
    cross = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return raster(u, v, Fv[cross < 0], size)


def sil_pil(V, F, c2w, K, size, src):
    f = size / src
    Xc = (V - c2w[:3, 3]) @ c2w[:3, :3]
    z = -Xc[:, 2]
    img = Image.new("L", (size, size), 0)
    if (z <= 1e-6).all():
        return np.zeros((size, size), bool)
    zs = np.where(z > 1e-6, z, np.nan)
    u = f * (K[0][0] * Xc[:, 0] / zs + K[0][2])
    v = f * (-K[1][1] * Xc[:, 1] / zs + K[1][2])
    d = ImageDraw.Draw(img)
    for tri in F:
        if (z[tri] > 1e-6).all():
            d.polygon([(float(u[i]), float(v[i])) for i in tri], fill=1)
    return np.array(img, bool)


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


# ----------------------------------------------------------------- target + fit
class Target:
    def __init__(self, tdir: Path):
        self.rig = load_rig_for(tdir)
        info = json.loads(layout.info(tdir).read_text())
        self.norm = info["normalization"]
        self.c = np.asarray(self.norm["center"], float)
        self.s = float(self.norm["scale"])
        self.src = max(self.rig["width"], self.rig["height"])
        self.cams, self.low = {}, {}
        for cam in self.rig["cameras"]:
            mp = layout.render(tdir, cam["name"], "_mask")
            if mp.exists():
                m = np.array(Image.open(mp).convert("L")) > 127
                self.cams[cam["name"]] = (np.asarray(cam["pose_c2w"], float), np.asarray(cam_K(cam, self.rig), float))
                self.low[cam["name"]] = {sz: np.array(Image.fromarray(m).resize((sz, sz), Image.NEAREST))
                                         for sz in (COARSE, FINE, FINAL)}


FIT = {"polish": 3, "fev": 600, "dims": list(range(8))}   # the search (judge_score, repose). 12 programs, 12 workers:
# PIL raster 79 s per program; fast raster 20 s and +0.012 mean IoU (better poses); fast + 2 polish, 7 dof (no
# separate scale), 400 evals: 9 s but -0.006 (worst -0.019); 250 evals: 6 s, -0.025 (worst -0.111).


def free_fit(T: Target, V, F, warm=None, up=True, polish=None, fev=None, dims=None, tilt=None):
    """per view: the pose x (8: rotation vector, move, log scale, log zoom) that best fits that view's mask.
    Cold: 24 axis-aligned starts, the best 3 polished. Warm ({view: x} of the current program): x polished,
    plus the best coarse start if it beats x by 0.02. up: poses from above the table only (MIN_ELEV, Z-up
    starts; for the images); up=False: any pose, all 24 starts (the judge). -> {view: (IoU at FINAL px, x)}"""
    # tilt (deg): the part must rest on one of its faces - some program axis within `tilt` of the target's vertical
    # (the table normal) - so a view keeps the photo's height above the table and cannot escape to a near top-down
    # view where heights are invisible (results/camfree/example_00051954)
    cos_t = None if tilt is None else np.cos(np.radians(tilt))
    c0 = (V.min(0) + V.max(0)) / 2
    out = {}
    for n, (c2w, K) in T.cams.items():
        def cost(x, sz):
            R, s_ = rotvec(x[:3]), np.exp(x[6])
            d = R.T @ (c2w[:3, 3] - c0 - x[3:6]) / s_          # camera, in the unmoved part's frame
            elev = np.degrees(np.arcsin(np.clip(d[2] / (np.linalg.norm(d) + 1e-12), -1, 1)))
            if up and elev < MIN_ELEV:
                return 1.0 + (MIN_ELEV - elev) / 90            # from below: never chosen
            if cos_t is not None:
                a = np.abs(R[2])                                # the vertical, in the program's axes
                if a.max() < cos_t:
                    return 1.0 + (cos_t - a.max())
            Kx = K.copy()
            Kx[0, 0] *= np.exp(x[7])
            Kx[1, 1] *= np.exp(x[7])
            return 1 - iou(sil(place(V, x, c0), F, c2w, Kx, sz, T.src), T.low[n][sz])
        coarse = sorted(((cost(np.r_[log_rot(h), 0, 0, 0, 0, 0.0], COARSE), np.r_[log_rot(h), 0, 0, 0, 0, 0.0])
                         for h in R24 if not up or h[2, 2] > 0.5), key=lambda s: s[0])   # up: Z stays up
        if warm and n in warm:
            xw = np.asarray(warm[n], float)
            cw = cost(xw, COARSE)
            starts, fev = [xw] + [x for c, x in coarse[:1] if c < cw - 0.02], 400
        else:
            starts, fev = [x for _, x in coarse[:polish or FIT["polish"]]], fev or FIT["fev"]
        idx = np.array(dims or FIT["dims"])         # the pose numbers searched; the others stay at the start's
        best = None
        for x0 in starts:
            def sub(y, x0=x0):
                x = x0.copy()
                x[idx] = y
                return cost(x, FINE)
            r = minimize(sub, x0[idx], method="Powell", options={"maxfev": fev, "xtol": 1e-3, "ftol": 1e-4})
            if best is None or r.fun < best[0]:
                x = x0.copy()
                x[idx] = r.x
                best = (r.fun, x)
        out[n] = (1 - cost(best[1], FINAL), best[1])
    return out


def posed_camera(c2w, K, x, c0):
    """the camera that sees the UNMOVED part as camera c2w sees the part placed by x (same image)"""
    R, s, t = rotvec(x[:3]), np.exp(x[6]), x[3:6]
    o = c2w[:3, 3]
    P = np.eye(4)
    P[:3, :3] = R.T @ c2w[:3, :3]
    P[:3, 3] = c0 + R.T @ (o - c0 - t) / s
    Kp = np.array(K, float).copy()
    Kp[0, 0] *= np.exp(x[7])
    Kp[1, 1] *= np.exp(x[7])
    return P, Kp


def _axes(v, thresh=0.4):
    order = np.argsort(-np.abs(v))
    return "".join(f"{'+' if v[i] > 0 else '-'}{'XYZ'[i]}" for i in order[:2] if i == order[0] or abs(v[i]) >= thresh)


def view_desc(P, c0) -> str:
    """where a posed camera sees the part from, in the program's axes (as data/realcad_targets.view_desc)"""
    d = (P[:3, 3] - c0) / np.linalg.norm(P[:3, 3] - c0)
    elev = np.degrees(np.arcsin(np.clip(d[2], -1, 1)))
    return (f"seen from {_axes(d)}, {elev:.0f} deg above the XY plane; "
            f"image right ~ {_axes(P[:3, 0])}, image up ~ {_axes(P[:3, 1])}")


def repose(target_dir: Path, cand_dir: Path, warm=None, judge=True) -> dict:
    """fit the per-view poses (from above the table), re-render cand_dir's views at them, and compute the keep
    score (judge_score) -> {"free", "views", "shown_iou", "poses", "view_desc"}"""
    from generate_solid import render_mesh
    T = Target(target_dir)
    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V = (np.asarray(mesh.vertices, float) - T.c) * T.s
    F = np.asarray(mesh.faces)
    fit = free_fit(T, V, F, warm)
    c0 = (V.min(0) + V.max(0)) / 2
    rig = dict(T.rig, cameras=[])
    desc = {}
    for cam in T.rig["cameras"]:
        if cam["name"] in fit:
            P, Kp = posed_camera(*T.cams[cam["name"]], fit[cam["name"]][1], c0)
            rig["cameras"].append(dict(cam, pose_c2w=P.tolist(), K=Kp.tolist()))
            desc[cam["name"]] = view_desc(P, c0)
    # depth: wide planes, the zoom moves the posed camera nearer or farther
    rig["znear"], rig["zfar"] = min(rig["znear"], 1e-3), max(rig["zfar"], 1e3)
    info = json.loads(layout.info(cand_dir).read_text())
    render_mesh(mesh, cand_dir, rig, T.norm, info)
    js = judge_score(target_dir, cand_dir) if judge else         {"free": float(np.mean([v for v, _ in fit.values()])), "views": {}}   # judge=False: logged only
    out = {"free": js["free"], "views": js["views"],          # the keep score (any pose, cold)
           "shown_iou": {n: round(float(v), 4) for n, (v, _) in fit.items()},   # at the posed images
           "poses": {n: [float(a) for a in x] for n, (_, x) in fit.items()}, "view_desc": desc}
    layout.internal(cand_dir, FILE).write_text(json.dumps(out, indent=1))
    return out


def judge_score(target_dir: Path, cand_dir: Path) -> dict:
    """the keep score, exactly as validated offline (results/camfit_rescore: 73% right per-round calls with
    picked cameras, 56% with VGGT's, 77% with GT-fit; results/camfree/offline_check.md: a variant with
    warm starts, Z-up poses and a 0.005 margin fell to 58/42/77%): a COLD fit per view, any pose, 24 starts.
    Deterministic for a given program, so an unchanged program gets the same score. -> {"free", "views"}"""
    T = Target(target_dir)
    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V = (np.asarray(mesh.vertices, float) - T.c) * T.s
    fit = free_fit(T, V, np.asarray(mesh.faces), up=False)
    return {"free": float(np.mean([v for v, _ in fit.values()])),
            "views": {n: round(float(v), 4) for n, (v, _) in fit.items()}}


# ------------------------------------------------------------ depth-box judge (results/judge_bench)
_SIZES = {}


def depthbox_score(target_dir: Path, cand_dir: Path):
    """IoU of the program's oriented-box proportions with the camera-free depth sizes (data/depth_box.py);
    no pose fit. 76% right pair calls on the 8 loop parts (results/judge_bench). None if no depth sizes."""
    sys.path.insert(0, str(Path(__file__).resolve().parent / "data"))
    import depth_box
    key = str(Path(target_dir).resolve())
    if key not in _SIZES:
        _SIZES[key] = depth_box.target_sizes(target_dir)[0]
    pr = _SIZES[key]
    if pr is None:
        return None
    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    _, ext = trimesh.bounds.oriented_bounds(np.asarray(mesh.vertices, float))
    return float(depth_box.box_iou(np.sort(ext)[::-1], pr))


def sil_face_score(target_dir: Path, cand_dir: Path, tilt=10.0):
    """mean outline IoU at per-view poses resting on a face (any view direction, some program axis within `tilt`
    deg of the table normal); the lightest search, as scored in results/judge_bench (polish 2, 250 evaluations,
    7 pose numbers). Deterministic for a given program."""
    T = Target(target_dir)
    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V = (np.asarray(mesh.vertices, float) - T.c) * T.s
    fit = free_fit(T, V, np.asarray(mesh.faces), up=False, tilt=tilt, polish=2, fev=250, dims=[0, 1, 2, 3, 4, 5, 7])
    return float(np.mean([v for v, _ in fit.values()]))


_REND = None


def relief_score(target_dir: Path, cand_dir: Path, tilt=10.0):
    """the tie-breaker: at per-view poses resting on a face (free_fit tilt), the program's depth vs the photo's
    depth after a per-view scale + shift; minus the mean over views of median error / target depth range."""
    global _REND
    from PIL import Image
    T = Target(target_dir)
    mesh = trimesh.load(cand_dir / "solid.stl", force="mesh")
    V = (np.asarray(mesh.vertices, float) - T.c) * T.s
    F = np.asarray(mesh.faces)
    fit = free_fit(T, V, F, up=False, tilt=tilt)
    if _REND is None:
        from cq_render import CQRenderer
        _REND = CQRenderer(512, 512)
    dep = np.load(layout.depth(target_dir))
    c0 = (V.min(0) + V.max(0)) / 2
    m_n = trimesh.Trimesh(V, F, process=False)
    errs = []
    for n, (_, x) in fit.items():
        if n not in dep.files:
            continue
        P, Kp = posed_camera(*T.cams[n], x, c0)
        _, dc, mc = _REND.render_pose(m_n, P, 1e-3, 1e3, K=Kp.tolist(), depth_only=True)
        mt = np.array(Image.open(layout.render(target_dir, n, "_mask")).convert("L")) > 127
        dt = dep[n].astype(np.float64)
        both = mt & mc & (dt > 0) & np.isfinite(dt)
        if both.sum() < 100:
            continue
        A = np.stack([dc[both], np.ones(both.sum())], 1)
        coef, *_ = np.linalg.lstsq(A, dt[both], rcond=None)
        rng = np.percentile(dt[mt & (dt > 0)], 95) - np.percentile(dt[mt & (dt > 0)], 5)
        errs.append(np.median(np.abs(dt[both] - A @ coef)) / max(rng, 1e-9))
    return -float(np.mean(errs)) if errs else None


def load(cand_dir: Path):
    p = layout.internal(cand_dir, FILE)
    return json.loads(p.read_text()) if p.exists() else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("target", type=Path)
    ap.add_argument("candidate", type=Path)
    a = ap.parse_args()
    r = repose(a.target, a.candidate)
    print(json.dumps({k: r[k] for k in ("free", "views")}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
