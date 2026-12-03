"""Why do the camera-free depth sizes read thin plates too thin? Variants of depth_box.target_sizes, scored by
how well the TRUE shape's proportions match them (box IoU with the GT CAD's sorted sizes; 1 = the judge's
target is the truth). Same inputs as the judge: realcad_test50_v2_pc targets (512 crops, internal/depth.npz).

  erode   pixels trimmed off the mask edge (judge today: 3)
  q       % of points trimmed at each end along the box axes (today: 2)
  agg     how the per-view proportions are combined: median (today), max (each size from the view where it reads
          largest - a thin side seen edge-on reads too small, never too big), mean

    python data/depth_box_tune.py      # -> results/depth_box/tune.md, tune.csv
"""
import csv
import itertools
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
import depth_box as db  # noqa: E402

TG = ROOT / "data" / "generated" / "targets" / "realcad_test50_v2_pc"
OUT = ROOT / "results" / "depth_box"
ERODES, QS, AGGS = [0, 1, 2, 3], [0.0, 1.0, 2.0], ["median", "max", "mean"]


def per_view(part):
    """{(erode, q): [per-view proportions]}"""
    import layout
    from rig import cam_K, load_rig_for
    tdir = TG / part
    rig = load_rig_for(tdir)
    dep = np.load(layout.depth(tdir))
    out = {k: [] for k in itertools.product(ERODES, QS)}
    for cam in rig["cameras"]:
        n = cam["name"]
        mp = layout.render(tdir, n, "_mask")
        if n not in dep.files or not mp.exists():
            continue
        m0 = np.array(Image.open(mp).convert("L")) > 127
        D = dep[n].astype(np.float32)
        K = np.asarray(cam_K(cam, rig), float)
        for e in ERODES:
            m = ndimage.binary_erosion(m0, iterations=e) if e else m0
            vv, uu = np.nonzero(m & (D > 0) & np.isfinite(D))
            if len(vv) < 50:
                continue
            idx = np.random.default_rng(0).choice(len(vv), min(db.N_PTS, len(vv)), replace=False)
            u, v, z = uu[idx].astype(float), vv[idx].astype(float), D[vv[idx], uu[idx]].astype(float)
            P = np.stack([(u - K[0, 2]) / K[0, 0] * z, -(v - K[1, 2]) / K[1, 1] * z, -z], 1)
            for q in QS:
                b = db.trimmed_box(P, q) if q else db.prop(__import__("trimesh").bounds.oriented_bounds(P)[1])
                if b is not None:
                    out[(e, q)].append(db.prop(b))
    return part, out


def combine(per, agg):
    a = np.array(per)
    v = {"median": np.median, "max": np.max, "mean": np.mean}[agg](a, 0)
    return db.prop(v)


def main():
    gt = {r["part"]: np.array([1, float(r["gt_mid"]), float(r["gt_thin"])])
          for r in csv.DictReader(open(OUT / "boxes.csv", encoding="utf-8"))}
    parts = sorted(gt)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        res = dict(ex.map(per_view, parts))
    rows, summ = [], []
    for e, q, agg in itertools.product(ERODES, QS, AGGS):
        ious, th = [], []
        for p in parts:
            per = res[p][(e, q)]
            if not per:
                continue
            s = combine(per, agg)
            ious.append(db.box_iou(s, gt[p]))
            th.append(s[2] / gt[p][2])
            rows.append({"erode": e, "q": q, "agg": agg, "part": p, "mid": round(s[1], 3), "thin": round(s[2], 3),
                         "gt_iou": round(ious[-1], 3)})
        ious, th = np.array(ious), np.array(th)
        summ.append((e, q, agg, len(ious), ious.mean(), np.median(ious), (ious < 0.8).sum(), (ious < 0.7).sum(),
                     np.exp(np.median(np.log(th)))))
    with open(OUT / "tune.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    L = ["# Depth sizes: which variant matches the TRUE shapes' proportions?", "",
         __doc__.split("\n\n")[0].replace("\n", " "), "",
         "GT box score: box IoU of the GT CAD's sorted sizes with the depth sizes (best uniform scale). Thickness: "
         "median of depth thickness / true thickness (1 = unbiased).", "",
         "| erode px | trim % | per-view combine | parts | mean GT box score | median | parts < 0.8 | parts < 0.7 | thickness read as |",
         "|---|---|---|---|---|---|---|---|---|"]
    for e, q, agg, n, m, md, b8, b7, t in sorted(summ, key=lambda x: -x[4]):
        mark = " (judge today)" if (e, q, agg) == (3, 2.0, "median") else ""
        L.append(f"| {e} | {q:g} | {agg}{mark} | {n} | {m:.3f} | {md:.3f} | {b8} | {b7} | x{t:.2f} |")
    md = "\n".join(L) + "\n"
    (OUT / "tune.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
