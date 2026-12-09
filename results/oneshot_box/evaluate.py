"""Score the one-shot test (launch.sh): aln of every round-0 program, hull box vs depth box, 2 samples each."""
import csv
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import numpy as np  # noqa: E402

HERE = Path(__file__).parent
BOXES = {"hull": "hull box (today)", "depthview": "depth box (camera-free)"}


def aln(a):
    import trimesh
    import camfit_rescore as cr
    path, part = a
    try:
        return cr.true_aln(trimesh.load(path, force="mesh"), part, Path(path).with_name("solid.step"))
    except Exception:  # noqa: BLE001
        return None


def main():
    parts = [l.strip() for l in (HERE / "parts50.txt").read_text().splitlines() if l.strip()]
    jobs, keys = [], []
    for box in BOXES:
        for s in (1, 2):
            for p in parts:
                hits = sorted(ROOT.glob(f"runs/*_oneshot_{box}_s{s}_c*/parts/{p}/init/solid.stl"))
                keys.append((box, s, p))
                jobs.append((str(hits[-1]), p) if hits else None)
    with ProcessPoolExecutor(10) as ex:
        vals = list(ex.map(lambda_or_none, jobs))
    sc = dict(zip(keys, vals))
    with open(HERE / "scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["box", "sample", "part", "aln"])
        w.writerows([(*k, "" if v is None else round(v, 4)) for k, v in sc.items()])
    L = ["# One-shot with the depth size box vs the hull box (50 parts, 2 samples each)", "",
         "Gemini 3.8 Flash, round 0 only, targets `realcad_test50_v2_pc`. Only the size sentence of the prompt differs "
         "(`vlm.bbox_text`): hull = 'fits inside a box of about X x Y x Z (upper bound)'; depth = the camera-free "
         "per-view depth sizes, longest/middle/shortest. Score: aln (3D IoU after a similarity alignment to the GT "
         "CAD). A program that did not build counts 0.", "",
         "| box | sample 1 | sample 2 | mean of both | failed builds | parts >= 0.8 (mean of samples) |",
         "|---|---|---|---|---|---|"]
    per = {}
    for box, lab in BOXES.items():
        a = np.array([[sc[(box, s, p)] or 0.0 for p in parts] for s in (1, 2)])
        fails = sum(sc[(box, s, p)] is None for s in (1, 2) for p in parts)
        per[box] = a.mean(0)
        L.append(f"| {lab} | {a[0].mean():.3f} | {a[1].mean():.3f} | **{a.mean():.3f}** | {fails} | {(per[box] >= 0.8).sum()} |")
    d = per["depthview"] - per["hull"]
    L += ["", f"Paired by part (mean of the 2 samples): depth - hull = {d.mean():+.3f} mean, {np.median(d):+.3f} median; "
          f"W/T/L {(d > 0.02).sum()}/{(abs(d) <= 0.02).sum()}/{(d < -0.02).sum()} (|Δ| ≤ 0.02 = tie). "
          f"Bootstrap 95% CI of the mean: {boot(d)}.", ""]
    for box, lab in BOXES.items():
        a = np.array([[sc[(box, s, p)] or 0.0 for p in parts] for s in (1, 2)])
        L.append(f"- Sample-to-sample spread, {lab}: mean |s1 - s2| = {np.abs(a[0] - a[1]).mean():.3f}.")
    L += ["", "| part | hull s1 | hull s2 | depth s1 | depth s2 |", "|---|---|---|---|---|"]
    f = lambda v: "fail" if v is None else f"{v:.3f}"
    for p in parts:
        L.append(f"| {p} | " + " | ".join(f(sc[(b, s, p)]) for b in BOXES for s in (1, 2)) + " |")
    md = "\n".join(L) + "\n"
    (HERE / "README.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(("\n".join(L[:16]) + "\n").encode("utf-8"))


def lambda_or_none(j):
    return None if j is None else aln(j)


def boot(d, n=5000):
    rng = np.random.default_rng(0)
    m = [rng.choice(d, len(d)).mean() for _ in range(n)]
    return f"[{np.percentile(m, 2.5):+.3f}, {np.percentile(m, 97.5):+.3f}]"


if __name__ == "__main__":
    main()
