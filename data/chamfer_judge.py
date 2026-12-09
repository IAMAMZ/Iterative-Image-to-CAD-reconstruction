"""Depth chamfer judge (user's idea): per photo, the masked depth lifted into 3D (camera frame, that view's
intrinsics only; as data/depth_box.target_sizes), the program placed on those points by a search over many
rotations (24 cube rotations, each refined by rigid ICP), the lowest distance kept. No cameras, no rendering.

  half     one-sided chamfer: photo points -> program surface (the photo sees only part of the object, so the
           program is not charged for what the photo cannot see). Trimmed mean (90 %) / program's longest side.
  visible  half + the other direction for the program surface that FACES the camera at that pose
           (back-face test; self-occlusion ignored): program-visible points -> photo points.
  part2/3  user's idea: half + the other direction for the program's CLOSEST 1/2 (or 1/3) of its surface points
           (a photo shows roughly that share of the surface): no visibility test; a too-big or too-thick program
           is charged because its closest share spreads beyond the photo's points.
Scale: VGGT depth has no scale, and with a free scale the one-sided distance prefers a too-big program (a big
enough box contains the visible corner of any part), so each view's points are scaled so their fitted box's
longest side equals the program's. Score = minus the mean over views (higher = better).

    python data/chamfer_judge.py [jobs]     # programs of results/judge_bench/programs.csv -> chamfer.csv, chamfer.md
"""
import csv
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
OUT = ROOT / "results" / "judge_bench"
TG = ROOT / "data" / "generated" / "targets" / "realcad_test50_v2_pc"
N_DATA, N_MODEL, ITERS, TRIM = 1500, 12000, 15, 0.9


def rot24():
    import itertools
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([1, -1], repeat=3):
            R = np.zeros((3, 3))
            for i, (p, s) in enumerate(zip(perm, signs)):
                R[i, p] = s
            if np.linalg.det(R) > 0:
                out.append(R)
    return out


R24 = rot24()


def view_clouds(tdir, erode=3):
    """[(points in the camera frame, longest side of their fitted box)] per view"""
    import layout
    from PIL import Image
    from rig import cam_K, load_rig_for
    from scipy import ndimage
    import depth_box as db
    rig = load_rig_for(tdir)
    dep = np.load(layout.depth(tdir))
    out = []
    for cam in rig["cameras"]:
        n = cam["name"]
        mp = layout.render(tdir, n, "_mask")
        if n not in dep.files or not mp.exists():
            continue
        m = ndimage.binary_erosion(np.array(Image.open(mp).convert("L")) > 127, iterations=erode)
        D = dep[n].astype(np.float32)
        vv, uu = np.nonzero(m & (D > 0) & np.isfinite(D))
        if len(vv) < 100:
            continue
        idx = np.random.default_rng(0).choice(len(vv), min(N_DATA, len(vv)), replace=False)
        u, v, z = uu[idx].astype(float), vv[idx].astype(float), D[vv[idx], uu[idx]].astype(float)
        K = np.asarray(cam_K(cam, rig), float)
        P = np.stack([(u - K[0, 2]) / K[0, 0] * z, -(v - K[1, 2]) / K[1, 1] * z, -z], 1)
        b = db.trimmed_box(P, 0.0)
        if b is not None:
            out.append((P, float(b[0])))
    return out


def kabsch(A, B):
    """R, t minimising |R A + t - B|"""
    ca, cb = A.mean(0), B.mean(0)
    U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    return R, cb - R @ ca


def tmean(x):
    x = np.sort(x)
    return float(x[: max(1, int(len(x) * TRIM))].mean())


def score_view(P, longest, M, Nm, tree, L):
    """P: photo points (camera frame); M, Nm: program surface points + normals; L: program's longest side"""
    from scipy.spatial import cKDTree
    D = (P - P.mean(0)) * (L / longest)          # photo points in program units, centred
    cam = -P.mean(0) * (L / longest)             # the camera (origin of P) in the same frame
    ptree = cKDTree(D)
    best = {"half": np.inf, "visible": np.inf, "part2": np.inf, "part3": np.inf}
    for R0 in R24:
        R, t = R0, M.mean(0)                     # photo -> program frame: x' = R x + t
        for _ in range(ITERS):
            X = D @ R.T + t
            _, j = tree.query(X)
            R, t = kabsch(D, M[j])
        X = D @ R.T + t
        dh, _ = tree.query(X)
        h = tmean(dh) / L
        c = R @ cam + t                          # camera in the program frame
        vis = ((c - M) * Nm).sum(1) > 0
        if vis.sum() > 50:
            dv, _ = ptree.query((M[vis] - t) @ R)   # program-visible points -> photo points (photo frame)
            v = 0.5 * (h + tmean(dv) / L)
        else:
            v = np.inf
        da = np.sort(ptree.query((M - t) @ R)[0])   # every program point -> photo points
        sc = {"half": h, "visible": v,
              "part2": 0.5 * (h + da[: len(da) // 2].mean() / L), "part3": 0.5 * (h + da[: len(da) // 3].mean() / L)}
        best = {k: min(best[k], sc[k]) for k in best}
    return best


_CLOUDS = {}


def judge(p):
    import trimesh
    from scipy.spatial import cKDTree
    t0 = time.time()
    try:
        if p["part"] not in _CLOUDS:
            _CLOUDS[p["part"]] = view_clouds(TG / p["part"])
        mesh = trimesh.load(p["path"], force="mesh")
        M, fi = trimesh.sample.sample_surface(mesh, N_MODEL, seed=0)
        Nm = mesh.face_normals[fi]
        _, ext = trimesh.bounds.oriented_bounds(np.asarray(mesh.vertices, float))
        L = float(np.max(ext))
        tree = cKDTree(M)
        per = [score_view(P, lg, M, Nm, tree, L) for P, lg in _CLOUDS[p["part"]]]
        return {**p, **{k: -float(np.mean([v[k] for v in per])) for k in per[0]}, "sec": round(time.time() - t0, 1)}
    except Exception as e:  # noqa: BLE001
        return {**p, "note": f"{type(e).__name__}: {str(e)[:150]}"}


def main():
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    progs = [{"part": r["part"], "path": r["path"], "aln": r["aln"], "source": r["source"]}
             for r in csv.DictReader(open(OUT / "programs.csv", encoding="utf-8")) if not r.get("note")]
    progs += [{"part": part, "path": str(TG / part / "gt.stl"), "aln": "1.0", "source": "GT"}
              for part in sorted({p["part"] for p in progs})]
    progs.sort(key=lambda p: p["part"])          # one part per worker chunk -> clouds cached
    from concurrent.futures import ProcessPoolExecutor
    rows = []
    with ProcessPoolExecutor(jobs) as ex:
        for i, r in enumerate(ex.map(judge, progs, chunksize=8)):
            rows.append(r)
            if (i + 1) % 50 == 0:
                print(f"[{i + 1}/{len(progs)}] {r.get('sec')}s", flush=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT / "chamfer.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    report()


V = ["half", "visible", "part2", "part3"]


def report():
    import judge_bench as jb
    rows = [r for r in csv.DictReader(open(OUT / "chamfer.csv", encoding="utf-8")) if not r.get("note")]
    box = {os.path.normcase(r["path"]): float(r["box_new"]) for r in csv.DictReader(open(OUT / "rebox.csv", encoding="utf-8")) if r["box_new"]}
    rel = {os.path.normcase(r["path"]): float(r["relief"]) for r in csv.DictReader(open(OUT / "programs.csv", encoding="utf-8")) if r.get("relief")}
    for r in rows:
        r["aln"] = float(r["aln"])
        for k in V:
            r[k] = float(r[k])
        r["box"] = box.get(os.path.normcase(r["path"]))
        r["relief"] = rel.get(os.path.normcase(r["path"]))
    progs = [r for r in rows if r["source"] != "GT"]
    loop = {r["part"] for r in progs if r["source"].startswith("loop")}
    J = [("box", "depth box"), ("relief", "relief"), ("half", "chamfer, one-sided"), ("visible", "+ facing half"),
         ("part2", "+ closest 1/2"), ("part3", "+ closest 1/3")]
    L = ["# Depth chamfer judge (one-sided, many angles) on the pair benchmark", "", __doc__.split("\n\n")[0].replace("\n", " "), "",
         __doc__.split("\n\n")[1].replace("\n", " "), "", "Share of decisive pairs (|aln gap| > 0.02) ordered right, mean over parts.", "",
         "| parts | " + " | ".join(n for _, n in J) + " |", "|---|" + "---|" * len(J)]
    for lab, sel in (("8 loop parts", lambda r: r["part"] in loop), ("42 one-shot-only parts", lambda r: r["part"] not in loop)):
        rs = [r for r in progs if sel(r)]
        L.append(f"| {lab} | " + " | ".join(f"{jb.pair_acc(rs, k)[0]:.1%}" for k, _ in J) + " |")
    L += ["", "## 8 loop parts, by the pair's lower box score", "",
          "| lower box score | pairs | " + " | ".join(n for _, n in J) + " |", "|---|---|" + "---|" * len(J)]
    by = defaultdict(list)
    for r in progs:
        if r["part"] in loop:
            by[r["part"]].append(r)
    prs = [(a, b, a["aln"] - b["aln"]) for rs in by.values() for i, a in enumerate(rs) for b in rs[i + 1:]
           if abs(a["aln"] - b["aln"]) > 0.02 and a["box"] is not None and b["box"] is not None]
    edges = [0, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.01]
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [x for x in prs if lo <= min(x[0]["box"], x[1]["box"]) < hi]
        cells = []
        for k, _ in J:
            v = [0.5 if a[k] == b[k] else float((a[k] - b[k]) * d > 0) for a, b, d in sel if a[k] is not None and b[k] is not None]
            cells.append(f"{np.mean(v):.0%}" if v else "")
        L.append(f"| {lo:.2f}-{min(hi, 1):.2f} | {len(sel)} | " + " | ".join(cells) + " |")
    L += ["", "## Is the true shape ranked first? (share of the part's programs it beats)", "",
          "| parts | " + " | ".join(n for _, n in J if n != "relief") + " |", "|---|" + "---|" * (len(J) - 1)]
    for lab, sel in (("8 loop parts", lambda p: p in loop), ("all parts", lambda p: True)):
        cells = []
        for k, _ in J:
            if k == "relief":
                continue
            sh = []
            for part in {r["part"] for r in rows}:
                if not sel(part):
                    continue
                g = [r for r in rows if r["part"] == part and r["source"] == "GT"]
                ps = [r for r in progs if r["part"] == part and r[k] is not None]
                if g and ps and g[0][k] is not None:
                    sh.append(np.mean([g[0][k] > r[k] for r in ps]))
            cells.append(f"{np.mean(sh):.0%}")
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    md = "\n".join(L) + "\n"
    (OUT / "chamfer.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    report() if sys.argv[1:] == ["report"] else main()
