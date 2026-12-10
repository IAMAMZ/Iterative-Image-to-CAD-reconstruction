"""Offline re-score of saved refine.py candidates with camera-free silhouette scores (no Gemini).

Question: can a GT-free score that does NOT trust the estimated cameras pick better programs than the
gate did, or than Gemini's one-shot program?

Candidates: every program a run saved for a part: init (Gemini one-shot), init_fit (round 0 after the
mask fit), round_XX/ (each edit) and round_XX/mask_fit/ (the edit after its mask fit), kept or rejected.
Scores, all from the target's SAM masks only (crop renders, 512 px), never the GT:
  fixed   mean silhouette IoU through the target's cameras as they are (what the gate trusts)
  joint   the candidate moved rigidly + uniform scale (7 dof, one move for all views) to best fit the
          masks through the target's cameras (trusts the cameras' relative geometry)
  free    per view, the candidate posed freely (rotation, translation, focal: 7 dof per view) to best
          fit that view's mask; mean over views. Trusts no camera: "can this shape explain each photo?"
Truth (analysis only): 3D IoU after a similarity alignment to the GT CAD (realcad_eval.align, `aln`).

    python data/camfit_rescore.py --runs 'runs/2026-12-02_gtfree_*_part*' --out results/camfit_rescore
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
from scipy.optimize import minimize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
import realcad_eval as rce  # noqa: E402
from eval_realcad_recon import R24_LIST  # noqa: E402
from rig import cam_K, load_rig_for  # noqa: E402

COARSE, FINE, FINAL = 96, 160, 320       # render sizes (px) for start search, polish, final score


def rotvec(w):
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def sil(V, F, c2w, K, size, src=512):
    """exact silhouette of mesh (V world, F faces) through an OpenGL camera, at size x size px"""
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


class Target:
    def __init__(self, tdir: Path):
        rig = load_rig_for(tdir)
        info = json.loads((tdir / "internal" / "info.json").read_text())
        self.c = np.asarray(info["normalization"]["center"], float)
        self.s = float(info["normalization"]["scale"])
        self.cams, self.masks = {}, {}
        for cam in rig["cameras"]:
            mp = tdir / "renders" / f"{cam['name']}_mask.png"
            if mp.exists():
                self.cams[cam["name"]] = (np.asarray(cam["pose_c2w"], float), np.asarray(cam_K(cam, rig), float))
                self.masks[cam["name"]] = np.array(Image.open(mp).convert("L")) > 127
        self.low = {n: {sz: np.array(Image.fromarray(m).resize((sz, sz), Image.NEAREST)) for sz in (COARSE, FINE, FINAL)}
                    for n, m in self.masks.items()}


def place(V, x, c0):
    """rotate about the part's own centre c0, then move and scale: x = (rotvec, t, log s)"""
    return (V - c0) @ (np.exp(x[6]) * rotvec(x[:3])).T + c0 + x[3:6]


def scores(T: Target, mesh):
    V = (np.asarray(mesh.vertices, float) - T.c) * T.s
    F = np.asarray(mesh.faces)
    c0 = (V.min(0) + V.max(0)) / 2
    names = list(T.cams)
    out = {"fixed": float(np.mean([iou(sil(V, F, *T.cams[n], FINAL), T.low[n][FINAL]) for n in names]))}

    # joint: one similarity for all views through the target's cameras
    def jcost(x, sz):
        W = place(V, x, c0)
        return 1 - np.mean([iou(sil(W, F, *T.cams[n], sz), T.low[n][sz]) for n in names])
    starts = []
    for h in R24_LIST:
        w = _logR(h)
        x = np.r_[w, 0, 0, 0, 0.0]
        starts.append((jcost(x, COARSE), x))
    best = None
    for _, x0 in sorted(starts, key=lambda s: s[0])[:3]:
        r = minimize(lambda x: jcost(x, FINE), x0, method="Powell", options={"maxfev": 500, "xtol": 1e-3, "ftol": 1e-4})
        if best is None or r.fun < best[0]:
            best = (r.fun, r.x)
    out["joint"] = 1 - jcost(best[1], FINAL)

    # free: per view, the part posed freely (rotation, translation, focal) for that view alone
    per = [r[0] for r in free_fit(T, V, F, c0).values()]
    out["free"] = float(np.mean(per))
    out["free_min"] = float(np.min(per))
    return out


def free_fit(T: Target, V, F, c0, warm=None, n_cold=1):
    """per view: best IoU of the part posed freely (rotation, translation, log scale, log focal) for that view.
    Cold (warm=None): 24 axis-aligned starts at COARSE, the best 3 polished at FINE.
    Warm (warm = {view: x} from the previous program): the warm x is polished, plus the best `n_cold`
    coarse starts that beat it at COARSE (so a big change of shape is not missed). Returns {view: (iou, x)}."""
    out = {}
    for n in T.cams:
        c2w, K = T.cams[n]

        def vcost(x, sz):
            Kx = K.copy()
            Kx[0, 0] *= np.exp(x[7])
            Kx[1, 1] *= np.exp(x[7])
            return 1 - iou(sil(place(V, x[:7], c0), F, c2w, Kx, sz), T.low[n][sz])
        coarse = sorted(((vcost(np.r_[_logR(h), 0, 0, 0, 0, 0.0], COARSE), np.r_[_logR(h), 0, 0, 0, 0, 0.0])
                         for h in R24_LIST), key=lambda s: s[0])
        if warm is None or n not in warm:
            st, fev = [x for _, x in coarse[:3]], 600
        else:
            xw = np.asarray(warm[n], float)
            cw = vcost(xw, COARSE)
            st, fev = [xw] + [x for c, x in coarse[:n_cold] if c < cw - 0.02], 400
        b = None
        for x0 in st:
            r = minimize(lambda x: vcost(x, FINE), x0, method="Powell", options={"maxfev": fev, "xtol": 1e-3, "ftol": 1e-4})
            if b is None or r.fun < b[0]:
                b = (r.fun, r.x)
        out[n] = (1 - vcost(b[1], FINAL), b[1])
    return out


def work_warm(cs):
    """one part-run, candidates in the order they were made; each free fit starts from the previous one's"""
    import time
    rows, warm = [], None
    for c in cs:
        t0 = time.time()
        try:
            mesh = trimesh.load(c["path"], force="mesh")
            T = Target(Path(c["target"]))
            V = (np.asarray(mesh.vertices, float) - T.c) * T.s
            F = np.asarray(mesh.faces)
            c0 = (V.min(0) + V.max(0)) / 2
            fit = free_fit(T, V, F, c0, warm=warm)
            warm = {n: x for n, (_, x) in fit.items()}
            per = [v for v, _ in fit.values()]
            rows.append({**c, "free_warm": round(float(np.mean(per)), 4), "free_warm_min": round(float(np.min(per)), 4),
                         "sec": round(time.time() - t0, 1)})
        except Exception as e:  # noqa: BLE001
            rows.append({**c, "note": f"{type(e).__name__}: {str(e)[:120]}"})
    return rows


def _logR(R):
    ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if ang < 1e-9:
        return np.zeros(3)
    if np.pi - ang < 1e-6:                     # 180 deg: axis from the symmetric part
        w, v = np.linalg.eigh((R + np.eye(3)) / 2)
        return v[:, np.argmax(w)] * np.pi
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    return ax * ang


def true_aln(mesh, part, step=None):
    """3D IoU after a similarity alignment to the GT CAD. Mesh booleans when both meshes are watertight; otherwise
    the IoU of the CAD solids (data/cad_iou.py) if `step`, the program's solid.step, is given: an exported mesh
    with a few open seam edges no longer scores 0 when its solid is valid. 0 without `step`, or if the solid is
    not valid. Pass `step` only for an unmodified program mesh (the solid must be in the mesh's frame)."""
    g = rce.gt_cad(part, rce.RC / "test50")
    if not (mesh.is_watertight and g.is_watertight):
        if step is None or not Path(step).exists():
            return 0.0
        import cad_iou
        r = cad_iou.aln_cad_mesh(mesh, step, part)["aln_cad"]
        return 0.0 if r is None else float(r)
    M, _ = rce.align(mesh, g)
    p = mesh.copy()
    p.apply_transform(M)
    r = rce.iou(g, p)
    if r is None and step is not None and Path(step).exists():   # mesh boolean failed on closed meshes: use the solids
        import cad_iou
        r = cad_iou.aln_cad_mesh(mesh, step, part)["aln_cad"]
    return 0.0 if r is None else float(r)


def candidates(run: Path):
    cfg = json.loads((run / "config.json").read_text())
    for pid, tgt in cfg["targets"].items():
        pdir = run / "parts" / pid
        geo = pdir / "geo"
        if not geo.exists():
            continue
        res = json.loads((geo / "result.json").read_text()) if (geo / "result.json").exists() else {}
        final = Path(res.get("final_dir", "")).resolve() if res.get("final_dir") else None
        log = {}
        if (geo / "log.jsonl").exists():
            for l in (geo / "log.jsonl").read_text().splitlines():
                r = json.loads(l)
                log[r.get("round")] = r
        dirs = [("init", pdir / "init", 0)]
        if (geo / "init_fit").exists():
            dirs.append(("init_fit", geo / "init_fit", 0))
        for d in sorted(geo.glob("round_*")):
            k = int(d.name.split("_")[1])
            dirs.append((d.name, d, k))
            if (d / "mask_fit" / "solid.stl").exists():
                dirs.append((d.name + "/mask_fit", d / "mask_fit", k))
        for name, d, k in dirs:
            if (d / "solid.stl").exists():
                yield {"run": run.name, "part": pid, "target": str(ROOT / tgt), "cand": name, "path": str(d / "solid.stl"),
                       "round": k, "is_final": final is not None and d.resolve() == final,
                       "gate_w_iou": log.get(k, {}).get("w_iou") if name.startswith("round") else None}


def work(c):
    try:
        mesh = trimesh.load(c["path"], force="mesh")
        T = Target(Path(c["target"]))
        return {**c, **{k: round(v, 4) for k, v in scores(T, mesh).items()}, "aln": round(true_aln(mesh, c["part"], Path(c["path"]).with_name("solid.step")), 4)}
    except Exception as e:  # noqa: BLE001
        return {**c, "note": f"{type(e).__name__}: {str(e)[:120]}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/2026-12-02_gtfree_*_part*")
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "camfit_rescore")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--warm", action="store_true", help="free score only, warm-started along each part-run")
    a = ap.parse_args()
    cands = [c for r in sorted(ROOT.glob(a.runs)) for c in candidates(r)][:a.limit]
    if a.warm:
        return main_warm(a, cands)
    print(f"{len(cands)} candidates", flush=True)
    from concurrent.futures import ProcessPoolExecutor
    rows = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for i, r in enumerate(ex.map(work, cands)):
            rows.append(r)
            print(f"[{i + 1}/{len(cands)}] {r['run'][-12:]} {r['part']} {r['cand']:22s} aln {r.get('aln')} "
                  f"fixed {r.get('fixed')} joint {r.get('joint')} free {r.get('free')} {r.get('note', '')}", flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(a.out / "candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def order(c):
    """creation order: init, init_fit, then each round's edit before its mask fit"""
    n = c["cand"]
    return (0, 0) if n == "init" else (0, 1) if n == "init_fit" else (c["round"], 1 if n.endswith("mask_fit") else 0)


def main_warm(a, cands):
    from collections import defaultdict
    from concurrent.futures import ProcessPoolExecutor
    groups = defaultdict(list)
    for c in cands:
        groups[(c["run"], c["part"])].append(c)
    groups = [sorted(g, key=order) for g in groups.values()]
    print(f"{len(cands)} candidates in {len(groups)} part-runs (warm)", flush=True)
    rows = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for rs in ex.map(work_warm, groups):
            rows += rs
            print(f"{rs[0]['run'][-12:]} {rs[0]['part']}: {len(rs)} cands, {sum(r.get('sec', 0) for r in rs):.0f}s", flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    with open(a.out / "candidates_warm.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
