"""Judge benchmark: how often does a GT-free judge pick the truly better of two programs of the same part?

Programs: every saved program with a known true score (aln = 3D IoU after a similarity alignment to the GT CAD):
the 2026-12-02 GT-free loops and the GT-fit loop (results/camfit_rescore), the --camfree loop (results/camfree),
and the one-shots (results/oneshot_box). Every program of a part is judged against ONE target: the newest masks
and depth, data/generated/targets/realcad_test50_v2_pc/<part>.

Judges (higher = better; all GT-free):
  sil_any    mean silhouette IoU, each view posed freely (camfree.free_fit, any pose) - today's --camfree judge
  sil_face   the same, but the part must rest on one of its faces (some axis within 10 deg of the table normal),
             so a view keeps the photo's height above the table
  depthbox   IoU of the program's box proportions (oriented box, sorted sizes) with the camera-free depth sizes
             (data/depth_box.target_sizes); no pose fit
  relief     at the sil_face poses: the program's depth vs the photo's depth (VGGT) where both cover the pixel,
             after a per-view scale + shift fit; minus the median error / the target's depth range
Search: the lightest setting (2 polishes, 7 pose numbers, 250 evaluations; camfree FIT notes).

Score: per part, all pairs whose true aln differs by more than TIE; right = the judge ranks the truly better one
higher; the percentage per part, then the mean over parts. Also weighted by |aln difference|. Parts are split
into a design half and a test half (alternating in sorted order); combinations are tuned on design only.

    python data/judge_bench.py score      # all programs -> results/judge_bench/programs.csv
    python data/judge_bench.py report     # -> results/judge_bench/README.md
"""
import csv
import glob
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
OUT = ROOT / "results" / "judge_bench"
TG = ROOT / "data" / "generated" / "targets" / "realcad_test50_v2_pc"
TIE = 0.02
LIGHT = dict(polish=2, fev=250, dims=[0, 1, 2, 3, 4, 5, 7])
TILT = 10.0
JUDGES = ["sil_any", "sil_face", "depthbox", "relief"]


def collect():
    progs = {}
    rs = ROOT / "results"
    for f, src in ((rs / "camfit_rescore" / "candidates.csv", None), (rs / "camfit_rescore" / "gtfit" / "candidates.csv", None)):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r.get("aln"):
                s = r["run"].rsplit("_part", 1)[0].split("_", 1)[1]
                progs[os.path.normcase(r["path"])] = {"part": r["part"], "path": r["path"], "aln": float(r["aln"]),
                                                     "source": f"loop {s}"}
    for r in csv.DictReader(open(rs / "camfree" / "scores.csv", encoding="utf-8")):
        progs[os.path.normcase(r["path"])] = {"part": r["part"], "path": r["path"], "aln": float(r["aln"]),
                                             "source": "loop camfree"}
    for r in csv.DictReader(open(rs / "oneshot_box" / "scores.csv", encoding="utf-8")):
        if not r["aln"]:
            continue
        hits = sorted(glob.glob(str(ROOT / f"runs/*_oneshot_{r['box']}_s{r['sample']}_c*/parts/{r['part']}/init/solid.stl")))
        if hits:
            progs[os.path.normcase(hits[-1])] = {"part": r["part"], "path": hits[-1], "aln": float(r["aln"]),
                                                "source": f"one-shot {r['box']}"}
    return list(progs.values())


_R = None


def _renderer():
    global _R
    if _R is None:
        from cq_render import CQRenderer
        _R = CQRenderer(512, 512)
    return _R


_SIZES = {}


def judge(p):
    import trimesh
    import camfree as cf
    import depth_box
    t0 = time.time()
    try:
        tdir = TG / p["part"]
        T = cf.Target(tdir)
        mesh = trimesh.load(p["path"], force="mesh")
        V = (np.asarray(mesh.vertices, float) - T.c) * T.s
        F = np.asarray(mesh.faces)
        out = {}
        a = cf.free_fit(T, V, F, up=False, **LIGHT)
        out["sil_any"] = float(np.mean([v for v, _ in a.values()]))
        b = cf.free_fit(T, V, F, up=False, tilt=TILT, **LIGHT)
        out["sil_face"] = float(np.mean([v for v, _ in b.values()]))
        if p["part"] not in _SIZES:
            _SIZES[p["part"]] = depth_box.target_sizes(tdir)[0]
        pr = _SIZES[p["part"]]
        _, ext = trimesh.bounds.oriented_bounds(np.asarray(mesh.vertices, float))
        out["depthbox"] = None if pr is None else float(depth_box.box_iou(np.sort(ext)[::-1], pr))
        # relief at the sil_face poses
        import layout
        from PIL import Image
        dep = np.load(layout.depth(tdir))
        c0 = (V.min(0) + V.max(0)) / 2
        m_n = trimesh.Trimesh(V, F, process=False)
        errs = []
        for n, (_, x) in b.items():
            if n not in dep.files:
                continue
            P, Kp = cf.posed_camera(*T.cams[n], x, c0)
            _, dc, mc = _renderer().render_pose(m_n, P, 1e-3, 1e3, K=Kp.tolist(), depth_only=True)
            mt = np.array(Image.open(layout.render(tdir, n, "_mask")).convert("L")) > 127
            dt = dep[n].astype(np.float64)
            both = mt & mc & (dt > 0) & np.isfinite(dt)
            if both.sum() < 100:
                continue
            A = np.stack([dc[both], np.ones(both.sum())], 1)
            coef, *_ = np.linalg.lstsq(A, dt[both], rcond=None)
            res = np.abs(dt[both] - A @ coef)
            rng = np.percentile(dt[mt & (dt > 0)], 95) - np.percentile(dt[mt & (dt > 0)], 5)
            errs.append(np.median(res) / max(rng, 1e-9))
        out["relief"] = -float(np.mean(errs)) if errs else None
        return {**p, **{k: (None if v is None else round(v, 5)) for k, v in out.items()}, "sec": round(time.time() - t0, 1)}
    except Exception as e:  # noqa: BLE001
        return {**p, "note": f"{type(e).__name__}: {str(e)[:150]}"}


def score_all(jobs=12):
    progs = collect()
    print(f"{len(progs)} programs, {len({p['part'] for p in progs})} parts", flush=True)
    from concurrent.futures import ProcessPoolExecutor
    rows = []
    with ProcessPoolExecutor(jobs) as ex:
        for i, r in enumerate(ex.map(judge, progs, chunksize=4)):
            rows.append(r)
            if (i + 1) % 25 == 0:
                print(f"[{i + 1}/{len(progs)}]", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(OUT / "programs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ report
def pair_acc(rows, key, weighted=False):
    """mean over parts of the share of decisive pairs the judge orders right; -> (mean, n parts, n pairs)"""
    by = defaultdict(list)
    for r in rows:
        if r.get(key) is not None:
            by[r["part"]].append(r)
    accs, npairs = [], 0
    for rs in by.values():
        right = tot = 0.0
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                d = rs[i]["aln"] - rs[j]["aln"]
                if abs(d) <= TIE:
                    continue
                w = abs(d) if weighted else 1.0
                s = rs[i][key] - rs[j][key]
                right += w * (0.5 if s == 0 else float(s * d > 0))
                tot += w
                npairs += 1
        if tot:
            accs.append(right / tot)
    return (float(np.mean(accs)) if accs else float("nan")), len(accs), npairs


def zpart(rows, key):
    """the judge's score standardised within each part (so two judges can be added)"""
    by = defaultdict(list)
    for r in rows:
        if r.get(key) is not None:
            by[r["part"]].append(r[key])
    st = {p: (np.mean(v), np.std(v) or 1.0) for p, v in by.items()}
    return {id(r): (r[key] - st[r["part"]][0]) / st[r["part"]][1] for r in rows if r.get(key) is not None}


def report():
    rows = [r for r in csv.DictReader(open(OUT / "programs.csv", encoding="utf-8")) if not r.get("note")]
    for r in rows:
        r["aln"] = float(r["aln"])
        for k in JUDGES:
            r[k] = float(r[k]) if r.get(k) not in (None, "") else None
    parts = sorted({r["part"] for r in rows})
    design = set(parts[0::2])
    halves = {"design": [r for r in rows if r["part"] in design], "test": [r for r in rows if r["part"] not in design]}
    # combinations: sil_face + w * other (within-part z-scores), w chosen on the design half
    combos = {}
    for other in ("depthbox", "relief"):
        best = None
        for w in (0.25, 0.5, 1.0, 2.0, 4.0):
            for half in ("design", "test"):
                rs = halves[half]
                za, zb = zpart(rs, "sil_face"), zpart(rs, other)
                for r in rs:
                    r[f"c_{other}_{w}"] = za[id(r)] + w * zb[id(r)] if id(r) in za and id(r) in zb else None
            acc = pair_acc(halves["design"], f"c_{other}_{w}")[0]
            if best is None or acc > best[0]:
                best = (acc, w)
        combos[f"sil_face + {best[1]} x {other}"] = f"c_{other}_{best[1]}"
    allj = [(k, k) for k in JUDGES] + list(combos.items())
    n_src = defaultdict(int)
    for r in rows:
        n_src[r["source"]] += 1
    L = ["# Judge benchmark: pair decisions against the true 3D IoU", "",
         __doc__.split("\n\n")[1].replace("\n", " "), "",
         f"{len(rows)} programs, {len(parts)} parts (" + ", ".join(f"{k}: {v}" for k, v in sorted(n_src.items())) + ").",
         f"Pairs within {TIE} of each other are skipped. Design half: {len(design)} parts; test half: {len(parts) - len(design)}.", "",
         "| judge | test: right pairs (mean over parts) | test: weighted by IoU gap | design: right pairs | all parts | parts / pairs (all) |",
         "|---|---|---|---|---|---|"]
    for lab, key in allj:
        t, tw, d = pair_acc(halves["test"], key)[0], pair_acc(halves["test"], key, True)[0], pair_acc(halves["design"], key)[0]
        a, npart, npair = pair_acc(rows, key) if not key.startswith("c_") else (float("nan"), 0, 0)
        L.append(f"| {lab} | **{t:.1%}** | {tw:.1%} | {d:.1%} | {'' if key.startswith('c_') else f'{a:.1%}'} | "
                 f"{'' if key.startswith('c_') else f'{npart} / {npair}'} |")
    L += ["", "50% = a coin flip. Combinations add within-part standardised scores; the weight was chosen on the design half "
          "only, so the test column is the fair one for them.", "",
          "## By kind of part (all parts, single judges)", "",
          "| judge | loop parts (many programs each) | one-shot-only parts (4 programs each) |", "|---|---|---|"]
    loop_parts = {r["part"] for r in rows if r["source"].startswith("loop")}
    for k in JUDGES:
        a = pair_acc([r for r in rows if r["part"] in loop_parts], k)
        b = pair_acc([r for r in rows if r["part"] not in loop_parts], k)
        L.append(f"| {k} | {a[0]:.1%} ({a[1]} parts, {a[2]} pairs) | {b[0]:.1%} ({b[1]} parts, {b[2]} pairs) |")
    md = "\n".join(L) + "\n"
    (OUT / "README.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    {"score": score_all, "report": report}[sys.argv[1]]()
