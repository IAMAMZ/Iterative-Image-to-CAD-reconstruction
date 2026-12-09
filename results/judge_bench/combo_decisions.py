"""Depth box + outline (resting on a face) on the loops' REAL decisions (summary.py section 3: the program kept so
far vs that round's edit; decisive only). A rule says keep or reject; right = keep iff the edit is truly better.

  box            keep iff box rises
  outline        keep iff the face-resting outline score rises
  sum w          keep iff dbox/sd_box + w * doutline/sd_outline > 0 (sd = spread of that judge over the part's
                 programs, GT-free)
  box, else outline (m)   the box decides when |dbox| > m, otherwise the outline
  both agree     keep only if both rise (conservative)
  either         keep if either rises
Tuned rules (w, m): chosen on the other parts, tested on the held-out part (leave-one-part-out over all parts with
decisions); in-sample best in brackets. Accuracy pooled over decisions, +- its standard error.

    python results/judge_bench/combo_decisions.py   -> combo_decisions.md
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import summary as sm  # noqa: E402

P = sm.load()
D = [x for x in sm.decisions(P) if x["base"].get("box") is not None and x["cand"].get("box") is not None
     and x["base"].get("sil_face") is not None and x["cand"].get("sil_face") is not None]
sd = {}
by = defaultdict(list)
for p in P.values():
    by[p["part"]].append(p)
for part, ps in by.items():
    for k in ("box", "sil_face"):
        v = np.array([p[k] for p in ps if p.get(k) is not None])
        sd[(part, k)] = (v.std() if len(v) > 1 else 0) or 1.0
for x in D:
    part = x["base"]["part"]
    x["db"] = (x["cand"]["box"] - x["base"]["box"])
    x["zb"] = x["db"] / sd[(part, "box")]
    x["zo"] = (x["cand"]["sil_face"] - x["base"]["sil_face"]) / sd[(part, "sil_face")]
    x["better"] = x["cand"]["aln"] > x["base"]["aln"]
    x["part"] = part

W = [0.05, 0.1, 0.15, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
M = [0.0, 0.01, 0.02, 0.03, 0.05, 0.08]
RULES = {
    "box": (None, lambda x, _: x["db"] > 0),
    "outline": (None, lambda x, _: x["zo"] > 0),
    "sum w": (W, lambda x, w: x["zb"] + w * x["zo"] > 0),
    "box, else outline (m)": (M, lambda x, m: x["db"] > 0 if abs(x["db"]) > m else x["zo"] > 0),
    "both agree": (None, lambda x, _: x["db"] > 0 and x["zo"] > 0),
    "either": (None, lambda x, _: x["db"] > 0 or x["zo"] > 0),
}


def acc(sel, f, a):
    return float(np.mean([f(x, a) == x["better"] for x in sel])) if sel else float("nan")


def run(sel):
    """-> {rule: (held-out acc, in-sample best (acc, param))}"""
    parts = sorted({x["part"] for x in sel})
    out = {}
    for name, (grid, f) in RULES.items():
        if grid is None:
            out[name] = (acc(sel, f, None), None)
            continue
        hits = []
        for p in parts:
            tr = [x for x in sel if x["part"] != p]
            a = max(grid, key=lambda g: acc(tr, f, g))
            hits += [f(x, a) == x["better"] for x in sel if x["part"] == p]
        best = max(grid, key=lambda g: acc(sel, f, g))
        out[name] = (float(np.mean(hits)), (acc(sel, f, best), best))
    return out


def main():
    groups = [("all decisions", D),
              ("edits kept before: 0-1", [x for x in D if x["kept_before"] <= 1]),
              ("edits kept before: 2+", [x for x in D if x["kept_before"] >= 2]),
              ("loops judged by the depth box", [x for x in D if x["kind"] == "depth box"]),
              ("other loops", [x for x in D if x["kind"] != "depth box"])]
    res = {g: run(sel) for g, sel in groups}
    L = ["# Depth box + outline on the loops' real decisions", "", __doc__.split("\n    python")[0].replace("\n", " "), "",
         f"{len(D)} decisive decisions, {len({x['part'] for x in D})} parts, {len({x['run'] for x in D})} runs.", "",
         "| rule | " + " | ".join(f"{g} ({len(s)})" for g, s in groups) + " |", "|---|" + "---|" * len(groups)]
    for name in RULES:
        cells = []
        for g, sel in groups:
            h, b = res[g][name]
            se = np.sqrt(h * (1 - h) / len(sel))
            cells.append(f"{h:.0%} ±{se:.0%}" + ("" if b is None else f" [{b[0]:.0%} at {b[1]:g}]"))
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    md = "\n".join(L) + "\n"
    (HERE / "combo_decisions.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
