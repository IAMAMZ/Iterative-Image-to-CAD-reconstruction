"""NO LONGER RUNS: written against an uncommitted camfree.py that had MIN_GAIN; kept as the record of how the
results next to it were made.

Offline check of the --camfree judge as built (camfree.py: Z-up poses above the table, MIN_GAIN, the current
program re-fitted from the new one's poses) on the same per-round decisions as
results/camfit_rescore/decisions.md (no Gemini; truth = aln from results/camfit_rescore)."""
import csv
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

import camfree  # noqa: E402

HERE = Path(__file__).parent
RS = ROOT / "results" / "camfit_rescore"
TIE = 0.02
ARMS = {"gtfree_vggt": "VGGT cameras", "gtfree_pc": "picked cameras", "pair_vggt_signed": "GT-fit cameras"}


def pairs():
    sc = {}
    for f in (RS / "candidates.csv", RS / "gtfit" / "candidates.csv"):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            sc[(r["run"], r["part"], r["cand"])] = r
    for run in sorted({k[0] for k in sc}):
        for part in sorted({k[1] for k in sc if k[0] == run}):
            geo = ROOT / "runs" / run / "parts" / part / "geo"
            log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
            r0 = next(r for r in log if r["round"] == 0)
            cur = "init_fit" if r0.get("mask_fit", {}).get("kept") and (run, part, "init_fit") in sc else "init"
            tgt = sc[(run, part, "init")]["target"]
            for r in log:
                k = r["round"]
                if k == 0 or r.get("status") != "ok":
                    continue
                d = [x.name for x in geo.glob(f"round_{k:02d}_*")]
                if not d:
                    continue
                cand = d[0] + ("/mask_fit" if r.get("mask_fit", {}).get("kept") else "")
                a, b = sc.get((run, part, cur)), sc.get((run, part, cand))
                if a and b and a.get("aln") and b.get("aln"):
                    yield {"run": run, "part": part, "round": k, "target": tgt, "cur": a["path"], "cand": b["path"],
                           "delta": float(b["aln"]) - float(a["aln"]), "gate": bool(r.get("accepted")),
                           "old_free_keep": float(b["free"]) > float(a["free"])}
                if r.get("accepted"):
                    cur = cand


def fit(T, path, warm=None):
    m = trimesh.load(path, force="mesh")
    V = (np.asarray(m.vertices, float) - T.c) * T.s
    f = camfree.free_fit(T, V, np.asarray(m.faces), warm)
    return float(np.mean([v for v, _ in f.values()])), {n: x for n, (_, x) in f.items()}


def work(p):
    T = camfree.Target(Path(p["target"]))
    fc, pc = fit(T, p["cur"])                 # current: its own (cold) fit, as when it was scored
    fn, pn = fit(T, p["cand"], pc)            # new: warm from the current's poses (as in refine.py)
    fc2, _ = fit(T, p["cur"], pn)             # current again, from the new one's poses
    return {**p, "free_cur": max(fc, fc2), "free_new": fn,
            "keep": fn > max(fc, fc2) + camfree.MIN_GAIN}


if __name__ == "__main__":
    ps = list(pairs())
    print(len(ps), "decisions", flush=True)
    with ProcessPoolExecutor(10) as ex:
        out = list(ex.map(work, ps))
    with open(HERE / "offline_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    st = defaultdict(lambda: defaultdict(int))
    for o in out:
        arm = o["run"].rsplit("_part", 1)[0].split("_", 1)[1]
        if abs(o["delta"]) <= TIE:
            continue
        better = o["delta"] > 0
        for j, keep in (("old judge (gate)", o["gate"]), ("free, as tested offline", o["old_free_keep"]),
                        ("free, as built (camfree.py)", o["keep"])):
            s = st[(arm, j)]
            s["n"] += 1
            s["right"] += keep == better
            s["bk"] += better and keep
            s["b"] += better
            s["wr"] += (not better) and (not keep)
            s["w"] += not better
    L = ["# Offline check of the --camfree judge as built", "", __doc__.replace("\n", " "), "",
         "| cameras | judge | right calls | better edits kept | worse edits rejected |", "|---|---|---|---|---|"]
    for arm in ARMS:
        for j in ("old judge (gate)", "free, as tested offline", "free, as built (camfree.py)"):
            s = st.get((arm, j))
            if s:
                L.append(f"| {ARMS[arm]} | {j} | **{s['right'] / s['n']:.0%}** ({s['right']}/{s['n']}) | "
                         f"{s['bk']}/{s['b']} | {s['wr']}/{s['w']} |")
    md = "\n".join(L) + "\n"
    (HERE / "offline_check.md").write_text(md, encoding="utf-8")
    print(md)
