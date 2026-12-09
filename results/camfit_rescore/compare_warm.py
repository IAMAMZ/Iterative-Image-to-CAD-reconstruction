"""Warm vs cold free fit (data/camfit_rescore.py --warm vs default): same candidates, same truth (aln)."""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).parent
cold = {(r["run"], r["part"], r["cand"]): r for r in csv.DictReader(open(HERE / "candidates.csv", encoding="utf-8"))}
warm = {(r["run"], r["part"], r["cand"]): r for r in csv.DictReader(open(HERE / "candidates_warm.csv", encoding="utf-8"))}
rows = []
for k, c in cold.items():
    w = warm.get(k)
    if w and w.get("free_warm") and c.get("free"):
        rows.append({"arm": k[0].rsplit("_part", 1)[0].split("_", 1)[1], "part": k[1], "cand": k[2], "aln": float(c["aln"]),
                     "cold": float(c["free"]), "warm": float(w["free_warm"]), "sec": float(w["sec"]),
                     "final": c["is_final"] == "True"})
by = defaultdict(list)
for r in rows:
    by[(r["arm"], r["part"])].append(r)
d = np.array([r["warm"] - r["cold"] for r in rows])
L = ["# Warm-started vs cold free fit", "",
     f"{len(rows)} candidates, {len(by)} part-runs. Cold: 24 starts, best 3 polished (600 evals). Warm: start from the "
     "previous program's per-view fit (400 evals), plus the best coarse start if it beats the warm one by 0.02.", "",
     f"- Time per candidate (free fit only): warm {np.mean([r['sec'] for r in rows]):.1f} s mean. "
     "Cold run: about 2.2 h for fixed + joint + free on 10 workers (free alone not timed separately).",
     f"- Score warm - cold: mean {d.mean():+.4f}, median {np.median(d):+.4f}; warm lower by > 0.02 on "
     f"{(d < -0.02).sum()}/{len(d)}, higher by > 0.02 on {(d > 0.02).sum()}/{len(d)} "
     "(a lower score = the warm search missed a better pose).", "",
     "| score | median rho | mean rho |", "|---|---|---|"]
for s in ("cold", "warm"):
    rho = [spearmanr([r[s] for r in rs], [r["aln"] for r in rs]).correlation for rs in by.values()]
    rho = [x for x in rho if x == x]
    L.append(f"| {s} | {np.median(rho):+.2f} | {np.mean(rho):+.2f} |")
L += ["", "| arm | init (one-shot) | gate final | pick by cold | pick by warm | oracle |", "|---|---|---|---|---|---|"]
for arm in sorted({k[0] for k in by}):
    ks = [k for k in by if k[0] == arm]
    m = defaultdict(list)
    for k in ks:
        rs = by[k]
        init = next(r["aln"] for r in rs if r["cand"] == "init")
        m["init"].append(init)
        m["final"].append(next((r["aln"] for r in rs if r["final"]), init))
        m["cold"].append(max(rs, key=lambda r: r["cold"])["aln"])
        m["warm"].append(max(rs, key=lambda r: r["warm"])["aln"])
        m["oracle"].append(max(r["aln"] for r in rs))
    L.append(f"| {arm} ({len(ks)}) | " + " | ".join(f"{np.mean(m[x]):.3f}" for x in ("init", "final", "cold", "warm", "oracle")) + " |")
L += ["", "| arm | part | init | pick by cold | pick by warm |", "|---|---|---|---|---|"]
for (arm, p), rs in sorted(by.items()):
    c, w = max(rs, key=lambda r: r["cold"]), max(rs, key=lambda r: r["warm"])
    L.append(f"| {arm} | {p} | {next(r['aln'] for r in rs if r['cand'] == 'init'):.3f} | {c['aln']:.3f} ({c['cand']}) | {w['aln']:.3f} ({w['cand']}) |")
md = "\n".join(L) + "\n"
(HERE / "warm.md").write_text(md, encoding="utf-8")
print(md)
