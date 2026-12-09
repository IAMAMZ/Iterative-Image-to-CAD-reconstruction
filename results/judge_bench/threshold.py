"""User's idea: the box first, then the relief once the proportions are right. Offline on the pair benchmark
(fixed depth sizes, rebox.csv; relief from programs.csv, lightest search).
1) by bucket of the pair's LOWER box score: how often box and relief each order the pair right;
2) the rule "if both box scores > T: relief decides, else box (relief also within margin M)", per-part pair
   accuracy, T chosen leave-one-part-out on the 8 loop parts.
    python results/judge_bench/threshold.py   -> threshold.md"""
import csv, os, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
box = {os.path.normcase(r["path"]): float(r["box_new"]) for r in csv.DictReader(open(HERE / "rebox.csv", encoding="utf-8"))
       if r["box_new"]}
rows = []
for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")):
    k = os.path.normcase(r["path"])
    if r.get("note") or not r.get("relief") or k not in box:
        continue
    rows.append({"part": r["part"], "aln": float(r["aln"]), "box": box[k], "relief": float(r["relief"]),
                 "sil_any": float(r["sil_any"]), "sil_face": float(r["sil_face"]),
                 "loop": r["source"].startswith("loop")})
loop = {r["part"] for r in rows if r["loop"]}
by = defaultdict(list)
for r in rows:
    by[r["part"]].append(r)

def pairs(parts):
    for p in parts:
        rs = by[p]
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                d = rs[i]["aln"] - rs[j]["aln"]
                if abs(d) > 0.02:
                    yield p, rs[i], rs[j], d

def right(a, b, d, key):
    s = a[key] - b[key]
    return 0.5 if s == 0 else float(s * d > 0)

def rule(a, b, d, T, M):
    if (min(a["box"], b["box"]) > T) or abs(a["box"] - b["box"]) <= M:
        return right(a, b, d, "relief")
    return right(a, b, d, "box")

def acc(parts, T, M):
    per = defaultdict(list)
    for p, a, b, d in pairs(parts):
        per[p].append(rule(a, b, d, T, M))
    return np.mean([np.mean(v) for v in per.values()])

J = [("box", "depth box"), ("relief", "relief"), ("sil_face", "outline, resting on a face"), ("sil_any", "outline, any pose")]
L = ["# Box first, relief once the box is high? (offline, pair benchmark)", "", __doc__.split(chr(10))[1] + " " + __doc__.split(chr(10))[2], "",
     "## 1. Who is right, by the pair's lower box score", ""]
edges = [0, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.01]
for lab, ps in (("8 loop parts", sorted(loop)), ("42 one-shot-only parts (few pairs)", sorted(set(by) - loop))):
    L += [f"**{lab}** (share of pairs each judge orders right)", "",
          "| lower box score of the pair | pairs | " + " | ".join(n for _, n in J) + " |", "|---|---|" + "---|" * len(J)]
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [(a, b, d) for p, a, b, d in pairs(ps) if lo <= min(a["box"], b["box"]) < hi]
        cells = [f"{np.mean([right(a, b, d, k) for a, b, d in sel]):.0%}" if sel else "" for k, _ in J]
        L.append(f"| {lo:.2f}-{min(hi, 1):.2f} | {len(sel)} | " + " | ".join(cells) + " |")
    sel = list(pairs(ps))
    L.append(f"| **all** | {len(sel)} | " + " | ".join(f"{np.mean([right(a, b, d, k) for _, a, b, d in sel]):.0%}" for k, _ in J) + " |")
    L.append("")
TS, MS = [0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 2.0], [0.0, 0.03]
L += ["", "## 2. The threshold rule, pair accuracy (mean over parts); T = 2 means box only", "",
      "| T | margin 0 (8 loop) | margin 0 (42 other) | margin 0.03 (8 loop) | margin 0.03 (42 other) |", "|---|---|---|---|---|"]
for T in TS:
    L.append(f"| {T:g} | " + " | ".join(f"{acc(ps, T, M):.1%}" for M in MS for ps in (sorted(loop), sorted(set(by) - loop))) + " |")
held = []
for p in sorted(loop):
    tr = [q for q in loop if q != p]
    T, M = max(((T, M) for T in TS for M in MS), key=lambda tm: acc(tr, *tm))
    held.append((p, T, M, acc([p], T, M), acc([p], 2.0, 0.03)))
L += ["", "Leave-one-part-out on the 8 loop parts (T, margin chosen on the other 7):", "",
      "| held-out part | chosen T | margin | rule | box only (+relief within 0.03, the live judge) |", "|---|---|---|---|---|"]
L += [f"| {p} | {T:g} | {M:g} | {a:.0%} | {b:.0%} |" for p, T, M, a, b in held]
L.append(f"| **mean** | | | **{np.mean([h[3] for h in held]):.1%}** | **{np.mean([h[4] for h in held]):.1%}** |")
md = "\n".join(L) + "\n"
(HERE / "threshold.md").write_text(md, encoding="utf-8")
sys.stdout.buffer.write(md.encode("utf-8"))
