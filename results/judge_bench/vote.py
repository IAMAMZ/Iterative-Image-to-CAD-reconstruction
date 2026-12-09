"""User's idea: all 4 judges vote, each weighted by how reliable it is at its OWN score level.
Per judge k: the pair's lower k-score falls in one of 5 bins (quantiles of k's scores over all programs; no GT);
from the training parts, acc_k[bin] = share of pairs k orders right there; vote = sign(k difference) x
log(acc / (1 - acc)) (a judge worse than chance in a bin votes against itself). Sum of votes decides.
Leave-one-part-out on the 8 loop parts (bin accuracies learned on the other 7). Variants:
  own      each judge binned by its own score (the idea)
  boxbin   every judge binned by the pair's lower BOX score (how far the proportions are)
  own+gap  as own, and the vote also scaled by the judge's difference within the pair (within-part z units)
    python results/judge_bench/vote.py   -> vote.md"""
import csv, os, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ALL = ["box", "relief", "sil_face", "sil_any"]
J = sys.argv[1].split(",") if len(sys.argv) > 1 else ALL     # e.g. box,relief
TAG = "" if J == ALL else "_" + "_".join(J)
box = {os.path.normcase(r["path"]): float(r["box_new"]) for r in csv.DictReader(open(HERE / "rebox.csv", encoding="utf-8")) if r["box_new"]}
rows = []
for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")):
    k = os.path.normcase(r["path"])
    if r.get("note") or not r.get("relief") or k not in box or not r["source"].startswith("loop") and False:
        continue
    rows.append({"part": r["part"], "aln": float(r["aln"]), "box": box[k], "relief": float(r["relief"]),
                 "sil_face": float(r["sil_face"]), "sil_any": float(r["sil_any"]), "loop": r["source"].startswith("loop")})
loop = sorted({r["part"] for r in rows if r["loop"]})
rows = [r for r in rows if r["part"] in loop]
for k in ALL:                                 # within-part spread, for the gap variant
    for p in loop:
        v = np.array([r[k] for r in rows if r["part"] == p]); sd = v.std() or 1.0
        for r in rows:
            if r["part"] == p:
                r["sd_" + k] = sd
edges = {k: np.quantile([r[k] for r in rows], [0.2, 0.4, 0.6, 0.8]) for k in ALL}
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

def binof(a, b, k, mode):
    src = "box" if mode == "boxbin" else k
    return int(np.searchsorted(edges[src], min(a[src], b[src])))

def learn(parts, mode):
    c = defaultdict(lambda: [1.0, 2.0])               # Laplace: (right + 1) / (n + 2)
    for _, a, b, d in pairs(parts):
        for k in J:
            s = a[k] - b[k]
            if s != 0:
                c[(k, binof(a, b, k, mode))][0] += float(s * d > 0)
                c[(k, binof(a, b, k, mode))][1] += 1
    return {key: np.log(v[0] / (v[1] - v[0])) for key, v in c.items()}

def decide(a, b, w, mode):
    t = 0.0
    for k in J:
        s = a[k] - b[k]
        g = abs(s) / a["sd_" + k] if mode == "own+gap" else 1.0
        t += np.sign(s) * min(g, 3.0) * w.get((k, binof(a, b, k, "boxbin" if mode == "boxbin" else "own")), 0.0)
    return t

res = defaultdict(dict)
for p in loop:
    tr = [q for q in loop if q != p]
    for mode in ("own", "boxbin", "own+gap"):
        w = learn(tr, "boxbin" if mode == "boxbin" else "own")
        v = [0.5 if (t := decide(a, b, w, mode)) == 0 else float(t * d > 0) for _, a, b, d in pairs([p])]
        res[mode][p] = np.mean(v)
    res["box only"][p] = np.mean([0.5 if a["box"] == b["box"] else float((a["box"] - b["box"]) * d > 0) for _, a, b, d in pairs([p])])
wall = learn(loop, "own")
modes = ["box only", "own", "boxbin", "own+gap"]
L = [f"# Judges {', '.join(J)} vote, weighted by their reliability at their own score level", "", __doc__.split("\n\n")[0].replace("\n", " "), "",
     "Leave-one-part-out, share of decisive pairs right on the held-out part:", "",
     "| part | " + " | ".join(modes) + " |", "|---" * (len(modes) + 1) + "|"]
L += [f"| {p} | " + " | ".join(f"{res[m][p]:.0%}" for m in modes) + " |" for p in loop]
L.append("| **mean** | " + " | ".join(f"**{np.mean(list(res[m].values())):.1%}**" for m in modes) + " |")
L += ["", "Vote weights learned on all 8 parts, `own` (log-odds; 0 = coin flip, negative = votes the wrong way), bins = quintiles of that judge's score:", "",
      "| judge | bin edges | low | 2 | 3 | 4 | high |", "|---|---|---|---|---|---|---|"]
for k in J:
    L.append(f"| {k} | {', '.join(f'{e:.3f}' for e in edges[k])} | " + " | ".join(f"{wall.get((k, b), 0):+.2f}" for b in range(5)) + " |")
md = "\n".join(L) + "\n"
(HERE / f"vote{TAG}.md").write_text(md, encoding="utf-8")
sys.stdout.buffer.write(md.encode("utf-8"))
