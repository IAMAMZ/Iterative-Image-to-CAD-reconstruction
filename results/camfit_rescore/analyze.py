"""Summarise candidates.csv (data/camfit_rescore.py): does a camera-free score rank programs like the true
3D IoU, and would picking by it beat the one-shot (init) and the gate's final?"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).parent
# candidates.csv: the GT-free runs; gtfit/candidates.csv: the same loop with GT-fit cameras (run C of
# results/realcad_gtposes, arm pair_vggt_signed; its own Gemini round-0 programs, so its init differs)
rows = [r for f in (HERE / "candidates.csv", HERE / "gtfit" / "candidates.csv") if f.exists()
        for r in csv.DictReader(open(f, encoding="utf-8")) if r.get("aln")]
WARM = HERE / "candidates_warm.csv"
if WARM.exists():
    wk = {(r["run"], r["part"], r["cand"]): r.get("free_warm") for r in csv.DictReader(open(WARM, encoding="utf-8"))}
    for r in rows:
        r["free_warm"] = wk.get((r["run"], r["part"], r["cand"]))
for r in rows:
    for k in ("free_warm", "aln", "fixed", "joint", "free", "free_min", "gate_w_iou"):
        r[k] = float(r[k]) if r.get(k) not in (None, "", "None") else None
    r["is_final"] = r["is_final"] == "True"
by = defaultdict(list)
for r in rows:
    by[(r["run"].rsplit("_part", 1)[0].split("_", 1)[1], r["part"])].append(r)

SC = ["fixed", "joint", "free", "free_min"]
L = ["# Camera-free re-score of saved GT-free candidates", "",
     f"{len(rows)} candidates from {len(by)} part-runs ({', '.join(sorted({k[0] for k in by}))}). "
     "Truth = 3D IoU after a similarity alignment to the GT CAD (analysis only); scores use the SAM masks only.", "",
     "## Rank agreement with the truth (Spearman per part-run)", "", "| score | median rho | mean rho | part-runs |",
     "|---|---|---|---|"]
for s in SC + ["gate_w_iou"]:
    rho = []
    for rs in by.values():
        xs = [(r[s], r["aln"]) for r in rs if r[s] is not None]
        if len(xs) >= 4 and len({x for x, _ in xs}) > 1:
            rho.append(spearmanr(*zip(*xs)).correlation)
    rho = [x for x in rho if x == x]
    L.append(f"| {s} | {np.median(rho):+.2f} | {np.mean(rho):+.2f} | {len(rho)} |" if rho else f"| {s} | – | – | 0 |")
L += ["", "`gate_w_iou` = the gate's logged silhouette score, rounds only (no init).", "",
      "## Picking the best-scoring candidate per part-run (mean true aln)", "",
      "| arm | init (one-shot) | gate final | pick by fixed | pick by joint | pick by free | pick by free_min | oracle best |",
      "|---|---|---|---|---|---|---|---|"]
for arm in sorted({k[0] for k in by}):
    keys = [k for k in by if k[0] == arm]
    col = defaultdict(list)
    for k in keys:
        rs = by[k]
        col["init"].append(next(r["aln"] for r in rs if r["cand"] == "init"))
        fin = [r["aln"] for r in rs if r["is_final"]]
        col["final"].append(fin[0] if fin else next(r["aln"] for r in rs if r["cand"] == "init"))
        for s in SC:
            col[s].append(max(rs, key=lambda r: r[s])["aln"])
        col["oracle"].append(max(r["aln"] for r in rs))
    m = {k: np.mean(v) for k, v in col.items()}
    L.append(f"| {arm} ({len(keys)}) | {m['init']:.3f} | {m['final']:.3f} | {m['fixed']:.3f} | {m['joint']:.3f} | "
             f"{m['free']:.3f} | {m['free_min']:.3f} | {m['oracle']:.3f} |")
L += ["", "## Decision accuracy", "",
      "Pairs: every two candidates of a part-run whose true aln differs by more than 0.02 (closer pairs are ties, "
      "skipped). A judge decides a pair right if it scores the truly better one higher. Top-1: the judge's pick is "
      "within 0.02 of the part-run's best. Regret: best aln minus the pick's aln (mean).", "",
      "| arm | judge | pairs right | top-1 | regret |", "|---|---|---|---|---|"]
JUDGES = [("gate_w_iou", "old judge (gate silhouette, rounds only)"), ("fixed", "fixed cameras"),
          ("joint", "joint (one move, cameras trusted)"), ("free", "new judge: free, cold"),
          ("free_warm", "new judge: free, warm")]
for arm in sorted({k[0] for k in by}):
    keys = [k for k in by if k[0] == arm]
    for s_, lab in JUDGES:
        right = tot = top = 0
        reg = []
        for k in keys:
            rs = [r for r in by[k] if r.get(s_) is not None]
            if len(rs) < 2:
                continue
            for i in range(len(rs)):
                for j in range(i + 1, len(rs)):
                    a, b = rs[i], rs[j]
                    if abs(a["aln"] - b["aln"]) > 0.02:
                        tot += 1
                        right += (a[s_] - b[s_]) * (a["aln"] - b["aln"]) > 0
            best = max(r["aln"] for r in rs)
            pk = max(rs, key=lambda r: r[s_])["aln"]
            top += best - pk <= 0.02
            reg.append(best - pk)
        if tot:
            L.append(f"| {arm} | {lab} | {right / tot:.0%} ({right}/{tot}) | {top}/{len(reg)} | {np.mean(reg):.3f} |")
L += ["", "50% pairs right = a coin flip. The old judge is scored on rounds only (it never scored init), so its "
      "pairs and best differ slightly from the others'.", ""]
L += ["", "## Per part-run: what each score picks", "",
      "| arm | part | init | final | fixed pick | joint pick | free pick | best |", "|---|---|---|---|---|---|---|---|"]
for (arm, p), rs in sorted(by.items()):
    init = next(r for r in rs if r["cand"] == "init")
    fin = next((r for r in rs if r["is_final"]), init)
    pk = {s: max(rs, key=lambda r: r[s]) for s in ("fixed", "joint", "free")}
    best = max(rs, key=lambda r: r["aln"])
    L.append(f"| {arm} | {p} | {init['aln']:.3f} | {fin['aln']:.3f} | " +
             " | ".join(f"{pk[s]['aln']:.3f} ({pk[s]['cand']})" for s in ("fixed", "joint", "free")) +
             f" | {best['aln']:.3f} ({best['cand']}) |")
md = "\n".join(L) + "\n"
(HERE / "README.md").write_text(md, encoding="utf-8")
print(md)
