import os, sys, time, csv, random
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"; os.environ["OMP_NUM_THREADS"] = "1"
ROOT = r"C:/Users/metom/projects/image_to_cad/Iterative-Image-to-CAD-reconstruction-depth-pc"
sys.path.insert(0, ROOT)
from pathlib import Path
import numpy as np, trimesh
import camfree as cf
CFG = {"A old (PIL, 3 polish, 8 dof, 600)": ("pil", 3, 600, list(range(8))),
       "B fast raster": ("fast", 3, 600, list(range(8))),
       "C fast, 2 polish, 7 dof, 400": ("fast", 2, 400, [0, 1, 2, 3, 4, 5, 7]),
       "D fast, 2 polish, 7 dof, 250": ("fast", 2, 250, [0, 1, 2, 3, 4, 5, 7])}


def work(a):
    cfg, tgt, path = a
    ras, pol, fev, dims = CFG[cfg]
    cf.RASTER = ras
    T = cf.Target(Path(tgt))
    m = trimesh.load(path, force="mesh")
    V = (np.asarray(m.vertices, float) - T.c) * T.s; F = np.asarray(m.faces)
    c0 = (V.min(0) + V.max(0)) / 2
    t0 = time.time()
    fit = cf.free_fit(T, V, F, up=False, polish=pol, fev=fev, dims=dims)
    dt = time.time() - t0
    cf.RASTER = "pil"                                  # common yardstick for the final IoU
    ious = []
    for n, (_, x) in fit.items():
        c2w, K = T.cams[n]; Kx = K.copy(); Kx[0, 0] *= np.exp(x[7]); Kx[1, 1] *= np.exp(x[7])
        ious.append(cf.iou(cf.sil(cf.place(V, x, c0), F, c2w, Kx, cf.FINAL, T.src), T.low[n][cf.FINAL]))
    return cfg, path, float(np.mean(ious)), dt


if __name__ == "__main__":
    rows = list(csv.DictReader(open(Path(ROOT) / "results/camfit_rescore/candidates.csv", encoding="utf-8")))
    random.Random(1).shuffle(rows)
    seen, pick = set(), []
    for r in rows:
        if r["part"] not in seen and r.get("free"):
            seen.add(r["part"]); pick.append(r)
        if len(pick) == 12: break
    from concurrent.futures import ProcessPoolExecutor
    out = []
    for cfg in CFG:
        t0 = time.time()
        with ProcessPoolExecutor(12) as ex:
            res = list(ex.map(work, [(cfg, r["target"], r["path"]) for r in pick]))
        out.append((cfg, res, time.time() - t0))
    base = {p: s for _, p, s, _ in out[0][1]}
    for cfg, res, wall in out:
        d = np.array([s - base[p] for _, p, s, _ in res])
        print(f"{cfg:36s} wall {wall:6.0f}s  per program {np.mean([t for *_, t in res]):6.1f}s  score {np.mean([s for _, _, s, _ in res]):.4f}  "
              f"vs old: mean {d.mean():+.4f}, worst {d.min():+.4f}")
