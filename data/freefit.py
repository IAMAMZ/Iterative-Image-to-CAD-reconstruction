"""Camera-free mask fit: stretch a candidate per axis (X, Y, Z of the program) to fit the SAM masks,
each view with its own free pose, so no estimated camera is trusted.

refine.py --mask-fit (mask_fit.py) scales and moves the candidate to fit the masks THROUGH the target's
cameras; with wrong cameras it stretches the shape to explain a wrong view. Here every view gets its
own pose (rotation, translation, zoom; as the `free` judge in data/camfit_rescore.py), shared only
by the shape. Masks alone cannot tell the overall size (a bigger part farther away looks the same), so
the fit sets the PROPORTIONS: per-axis factors with product 1. The overall size is left as it is.

Search (alternating, all on low-res silhouettes):
  1. per-view free fit of the unstretched shape (24 starts, best 3 polished)
  2. three times: (a) the proportions (2 numbers) by Powell with the view poses fixed, started from
     the better of no stretch and the camera fit's factors; (b) every view's pose polished again
  3. kept only if the mean free IoU rose by more than 0.005 over no stretch.
Factors are bounded to [0.6, 1.6] as in mask_fit.py.

Offline test (no Gemini): for each saved init and raw edit, compare the true 3D IoU (aln) of
  raw / camera mask fit (what the run did) / camera-free fit.

    python data/freefit.py --runs 'runs/2026-12-02_gtfree_*_part*' 'runs/2026-11-30_pair_vggt_signed_part*'
"""
import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camfit_rescore as cr  # noqa: E402

LO, HI = np.log(0.6), np.log(1.6)
SZ = cr.FINE


def factors(p):
    """2 numbers -> per-axis factors with product 1, each within the bounds"""
    ls = np.clip(np.r_[p[0], p[1], -p[0] - p[1]], LO, HI)
    return np.exp(ls)


def stretch(V, s):
    c = (V.min(0) + V.max(0)) / 2
    return (V - c) * s + c


def view_cost(T, n, W, F, c0, x, sz):
    c2w, K = T.cams[n]
    Kx = K.copy()
    Kx[0, 0] *= np.exp(x[7])
    Kx[1, 1] *= np.exp(x[7])
    return 1 - cr.iou(cr.sil(cr.place(W, x[:7], c0), F, c2w, Kx, sz), T.low[n][sz])


def free_mean(T, W, F, poses, sz):
    c0 = (W.min(0) + W.max(0)) / 2
    return 1 - np.mean([view_cost(T, n, W, F, c0, poses[n], sz) for n in poses])


def polish(T, W, F, poses, fev=200):
    c0 = (W.min(0) + W.max(0)) / 2
    out = {}
    for n, x0 in poses.items():
        r = minimize(lambda x: view_cost(T, n, W, F, c0, x, SZ), x0, method="Powell",
                     options={"maxfev": fev, "xtol": 1e-3, "ftol": 1e-4})
        out[n] = r.x
    return out


def fit(T, V, F, cam_scale=None):
    """-> (factors, free IoU before, free IoU after, log)"""
    c0 = (V.min(0) + V.max(0)) / 2
    poses = {n: x for n, (_, x) in cr.free_fit(T, V, F, c0).items()}
    before = free_mean(T, V, F, poses, SZ)
    starts = [np.zeros(2)]
    if cam_scale is not None:                      # the camera fit's proportions, as a start
        ls = np.log(np.asarray(cam_scale, float))
        ls -= ls.mean()
        starts.append(ls[:2])
    p = max(starts, key=lambda q: free_mean(T, stretch(V, factors(q)), F, poses, SZ))
    for _ in range(3):
        r = minimize(lambda q: -free_mean(T, stretch(V, factors(q)), F, poses, SZ), p, method="Powell",
                     options={"maxfev": 120, "xtol": 1e-3, "ftol": 1e-4})
        p = r.x
        poses = polish(T, stretch(V, factors(p)), F, poses)
    after = free_mean(T, stretch(V, factors(p)), F, poses, SZ)
    s = factors(p)
    if after <= before + 0.005:
        return np.ones(3), before, before, "no gain"
    return s, before, after, None


def jobs(run: Path):
    """init and every raw edit of a run, with the camera fit the run did (if any)"""
    for c in cr.candidates(run):
        if c["cand"] == "init_fit" or c["cand"].endswith("/mask_fit"):
            continue
        geo = run / "parts" / c["part"] / "geo"
        log = {json.loads(l)["round"]: json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()}
        mf = log.get(c["round"], {}).get("mask_fit", {})
        cam_dir = geo / "init_fit" if c["cand"] == "init" else Path(c["path"]).parent / "mask_fit"
        yield {**c, "cam_fit_path": str(cam_dir / "solid.stl") if (cam_dir / "solid.stl").exists() else "",
               "cam_fit_used": bool(mf.get("kept")), "cam_scale": mf.get("scale")}


def work(c):
    t0 = time.time()
    try:
        T = cr.Target(Path(c["target"]))
        mesh = trimesh.load(c["path"], force="mesh")
        V = (np.asarray(mesh.vertices, float) - T.c) * T.s
        F = np.asarray(mesh.faces)
        s, b, a, note = fit(T, V, F, c["cam_scale"])
        fitted = mesh.copy()
        fitted.vertices = stretch(np.asarray(mesh.vertices, float), s)
        out = {"aln_raw": cr.true_aln(mesh, c["part"], Path(c["path"]).with_name("solid.step")), "aln_free_fit": cr.true_aln(fitted, c["part"]),
               "free_before": b, "free_after": a, "factors": "/".join(f"{x:.3f}" for x in s), "note": note or ""}
        if c["cam_fit_path"]:
            out["aln_cam_fit"] = cr.true_aln(trimesh.load(c["cam_fit_path"], force="mesh"), c["part"])
        out = {k: round(v, 4) if isinstance(v, float) else v for k, v in out.items()}
        return {**c, **out, "sec": round(time.time() - t0, 1)}
    except Exception as e:  # noqa: BLE001
        return {**c, "note": f"{type(e).__name__}: {str(e)[:120]}"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", default=["runs/2026-12-02_gtfree_*_part*", "runs/2026-11-30_pair_vggt_signed_part*"])
    ap.add_argument("--out", type=Path, default=cr.ROOT / "results" / "freefit")
    ap.add_argument("--jobs", type=int, default=10)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    cs = [c for pat in a.runs for r in sorted(cr.ROOT.glob(pat)) for c in jobs(r)][:a.limit]
    print(f"{len(cs)} programs", flush=True)
    from concurrent.futures import ProcessPoolExecutor
    rows = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for i, r in enumerate(ex.map(work, cs)):
            rows.append(r)
            print(f"[{i + 1}/{len(cs)}] {r['run'][11:30]} {r['part']} {r['cand']:20s} raw {r.get('aln_raw')} "
                  f"cam {r.get('aln_cam_fit')} free {r.get('aln_free_fit')} ({r.get('factors')}, {r.get('sec')}s) {r.get('note')}",
                  flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(a.out / "programs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
