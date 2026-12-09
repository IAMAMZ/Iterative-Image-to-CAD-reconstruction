"""Judges on the loops' REAL decisions (the program kept so far vs that round's edit), grouped by round number
and by how many edits had been kept before (the stage of the program). Loops whose programs are all scored in
the benchmark: the 2026-12-02 GT-free loops and the GT-fit loop (results/camfit_rescore; with a mask fit, the
fitted edit is the one compared when the run used it) and the --camfree loop. Decisive decisions only
(|aln gap| > 0.02). "the loop" = what the run actually decided (its own judge at the time).
    python results/judge_bench/by_round.py  -> by_round.md"""
import csv, json, os, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
nc = lambda p: os.path.normcase(os.path.abspath(p))
S = defaultdict(dict)
for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")):
    if not r.get("note"):
        S[nc(r["path"])].update(aln=float(r["aln"]), relief=float(r["relief"]), sil_face=float(r["sil_face"]), sil_any=float(r["sil_any"]))
for r in csv.DictReader(open(HERE / "rebox.csv", encoding="utf-8")):
    if r["box_new"]:
        S[nc(r["path"])]["box"] = float(r["box_new"])
for r in csv.DictReader(open(HERE / "chamfer.csv", encoding="utf-8")):
    if not r.get("note"):
        S[nc(r["path"])]["chamfer"] = float(r["part3"])
J = [("box", "depth box"), ("relief", "relief"), ("sil_face", "outline, on a face"), ("sil_any", "outline, any pose"),
     ("chamfer", "chamfer + closest 1/3"), ("loop", "the loop's own call")]
runs = set()
for f in (ROOT / "results/camfit_rescore/candidates.csv", ROOT / "results/camfit_rescore/gtfit/candidates.csv"):
    runs |= {r["run"] for r in csv.DictReader(open(f, encoding="utf-8"))}
runs |= {p.name for p in ROOT.glob("runs/2026-12-03_camfree_part*")}
dec, missing = [], 0
for run in sorted(runs):
    for geo in sorted((ROOT / "runs" / run / "parts").glob("*/geo")):
        if not (geo / "log.jsonl").exists():
            continue
        log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
        r0 = next((x for x in log if x["round"] == 0), {})
        cur = geo / "init_fit" / "solid.stl" if r0.get("mask_fit", {}).get("kept") else geo.parent / "init" / "solid.stl"
        kept = 0
        for x in log:
            if x["round"] == 0 or x.get("status") != "ok":
                continue
            d = next(iter(geo.glob(f"round_{x['round']:02d}_*")), None)
            if d is None:
                continue
            cand = d / "mask_fit" / "solid.stl" if x.get("mask_fit", {}).get("kept") and (d / "mask_fit" / "solid.stl").exists() else d / "solid.stl"
            a, b = S.get(nc(cur)), S.get(nc(cand))
            acc = bool(x.get("accepted"))
            if a and b and "aln" in a and "aln" in b:
                dec.append({"run": run, "part": geo.parent.name, "round": x["round"], "kept_before": kept, "base": a, "cand": b, "accepted": acc})
            else:
                missing += 1
            if acc:
                cur, kept = cand, kept + 1
def right(x, k):
    d = x["cand"]["aln"] - x["base"]["aln"]
    if k == "loop":
        return float(x["accepted"] == (d > 0))
    if k not in x["cand"] or k not in x["base"]:
        return None
    s = x["cand"][k] - x["base"][k]
    return 0.5 if s == 0 else float(s * d > 0)
dd = [x for x in dec if abs(x["cand"]["aln"] - x["base"]["aln"]) > 0.02]
def table(title, key, groups):
    L = [f"## {title}", "", f"| {key} | decisions | edit truly better | " + " | ".join(n for _, n in J) + " |", "|---|---|---|" + "---|" * len(J)]
    for lab, f in groups:
        sel = [x for x in dd if f(x)]
        cells = []
        for k, _ in J:
            v = [y for y in (right(x, k) for x in sel) if y is not None]
            cells.append(f"{np.mean(v):.0%}" if v else "")
        better = np.mean([x["cand"]["aln"] > x["base"]["aln"] for x in sel]) if sel else 0
        L.append(f"| {lab} | {len(sel)} | {better:.0%} | " + " | ".join(cells) + " |")
    return L + [""]
L = ["# Judges on the loops' real decisions, by round and by stage", "", __doc__.split("\n    python")[0].replace("\n", " "), "",
     f"{len(dec)} decisions with both programs scored ({missing} without), {len(dd)} decisive, "
     f"{len({x['run'] for x in dec})} runs, {len({x['part'] for x in dec})} parts.", ""]
L += table("By round", "round", [(str(r), lambda x, r=r: x["round"] == r) for r in range(1, 7)] + [("all", lambda x: True)])
L += table("By edits kept before this round", "kept before", [(str(k), lambda x, k=k: x["kept_before"] == k) for k in range(3)]
           + [("3+", lambda x: x["kept_before"] >= 3), ("all", lambda x: True)])
md = "\n".join(L)
(HERE / "by_round.md").write_text(md, encoding="utf-8")
sys.stdout.buffer.write(md.encode("utf-8"))
