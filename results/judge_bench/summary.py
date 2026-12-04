"""Judge benchmark, everything together (2026-12-03): the original programs (programs.csv, depth box re-scored with
the fixed sizes in rebox.csv, chamfer in chamfer.csv) plus today's depth-box loops (new_programs.csv, extend.py).
Programs with aln = 0 (not watertight) are left out. Judges (higher = better, all GT-free):
  box        depth-box proportions, fixed sizes (no 2 % trim)
  relief     program depth vs photo depth at the face-resting poses (lightest search)
  sil_face   outline at per-view poses resting on a face (lightest search)
  sil_any    outline at per-view free poses (lightest search)
  chamfer    depth chamfer, photo -> program + program's closest 1/3 -> photo (data/chamfer_judge.py)

    python results/judge_bench/summary.py   -> summary.md
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TIE = 0.02
J = [("box", "depth box"), ("relief", "relief"), ("sil_face", "outline, on a face"), ("sil_any", "outline, any pose"),
     ("chamfer", "chamfer + closest 1/3")]
nc = lambda p: os.path.normcase(os.path.abspath(p))  # noqa: E731
fl = lambda v: float(v) if v not in (None, "") else None  # noqa: E731


def load():
    P = {}
    for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")):
        if not r.get("note") and float(r["aln"]) > 0:
            P[nc(r["path"])] = {"part": r["part"], "path": r["path"], "aln": float(r["aln"]), "source": r["source"],
                                "relief": fl(r["relief"]), "sil_face": fl(r["sil_face"]), "sil_any": fl(r["sil_any"])}
    for r in csv.DictReader(open(HERE / "rebox.csv", encoding="utf-8")):
        if nc(r["path"]) in P:
            P[nc(r["path"])]["box"] = fl(r["box_new"])
    for r in csv.DictReader(open(HERE / "chamfer.csv", encoding="utf-8")):
        if nc(r["path"]) in P and not r.get("note"):
            P[nc(r["path"])]["chamfer"] = fl(r["part3"])
    for r in csv.DictReader(open(HERE / "new_programs.csv", encoding="utf-8")):
        if r.get("note") or float(r["aln"]) <= 0:
            continue
        P[nc(r["path"])] = {"part": r["part"], "path": r["path"], "aln": float(r["aln"]), "source": r["source"],
                            "box": fl(r["depthbox"]), "relief": fl(r["relief"]), "sil_face": fl(r["sil_face"]),
                            "sil_any": fl(r["sil_any"]), "chamfer": fl(r["part3"])}
    return P


def right(a, b, k):
    if a.get(k) is None or b.get(k) is None:
        return None
    d, s = a["aln"] - b["aln"], a[k] - b[k]
    return 0.5 if s == 0 else float(s * d > 0)


def pairs(progs):
    by = defaultdict(list)
    for p in progs:
        by[p["part"]].append(p)
    for part, rs in by.items():
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                if abs(a["aln"] - b["aln"]) > TIE:
                    yield part, a, b


def acc(progs, k):
    per = defaultdict(list)
    for part, a, b in pairs(progs):
        v = right(a, b, k)
        if v is not None:
            per[part].append(v)
    return np.mean([np.mean(v) for v in per.values()]) if per else float("nan"), len(per), sum(map(len, per.values()))


def decisions(P):
    """the loops' real decisions: (program kept so far, that round's edit)"""
    runs = set()
    for f in (ROOT / "results/camfit_rescore/candidates.csv", ROOT / "results/camfit_rescore/gtfit/candidates.csv"):
        runs |= {r["run"] for r in csv.DictReader(open(f, encoding="utf-8"))}
    for pat in ("2026-12-03_camfree_part*", "2026-12-03_dbjudge_part*", "2026-12-03_dbjudge2_part*", "2026-12-03_dbjudge42_part*"):
        runs |= {p.name for p in (ROOT / "runs").glob(pat)}
    out = []
    for run in sorted(runs):
        kind = "depth box" if "dbjudge" in run else "outline (free pose)" if "camfree" in run else "camera gate"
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
                mf = d / "mask_fit" / "solid.stl"
                cand = mf if x.get("mask_fit", {}).get("kept") and mf.exists() else d / "solid.stl"
                a, b = P.get(nc(cur)), P.get(nc(cand))
                if a and b and abs(b["aln"] - a["aln"]) > TIE:
                    out.append({"run": run, "kind": kind, "round": x["round"], "kept_before": kept, "base": a, "cand": b,
                                "accepted": bool(x.get("accepted"))})
                if x.get("accepted"):
                    cur, kept = cand, kept + 1
    return out


def main():
    P = load()
    progs = list(P.values())
    loop8 = {p["part"] for p in progs if p["source"].startswith("loop") and "dbjudge42" not in p["source"]}
    n_src = defaultdict(int)
    for p in progs:
        n_src[p["source"].split()[0] + (" " + p["source"].split()[1] if "dbjudge" in p["source"] else "")] += 1
    L = ["# Judge benchmark, everything together", "", __doc__.split("\n    python")[0].replace("\n", " "), "",
         f"{len(progs)} programs, {len({p['part'] for p in progs})} parts (" + ", ".join(f"{k}: {v}" for k, v in sorted(n_src.items())) + ").", "",
         "## 1. All pairs of programs of the same part (share ordered right, mean over parts)", "",
         "| parts | programs | pairs | " + " | ".join(n for _, n in J) + " |", "|---|---|---|" + "---|" * len(J)]
    sets = [("8 parts of the first loops", lambda p: p["part"] in loop8),
            (f"{len({p['part'] for p in progs}) - len(loop8)} other parts (now with the dbjudge42 loop)", lambda p: p["part"] not in loop8),
            (f"all {len({p['part'] for p in progs})} parts", lambda p: True)]
    for lab, f in sets:
        ps = [p for p in progs if f(p)]
        res = [acc(ps, k) for k, _ in J]
        L.append(f"| {lab} | {len(ps)} | {res[0][2]} | " + " | ".join(f"{r[0]:.1%}" for r in res) + " |")
    L += ["", f"## 2. By the pair's lower box score (all {len({p['part'] for p in progs})} parts, pairs pooled)", "",
          "| lower box score | pairs | " + " | ".join(n for _, n in J) + " |", "|---|---|" + "---|" * len(J)]
    prs = [(a, b) for _, a, b in pairs(progs) if a.get("box") is not None and b.get("box") is not None]
    edges = [0, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.01]
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [(a, b) for a, b in prs if lo <= min(a["box"], b["box"]) < hi]
        cells = []
        for k, _ in J:
            v = [y for y in (right(a, b, k) for a, b in sel) if y is not None]
            cells.append(f"{np.mean(v):.0%}" if v else "")
        L.append(f"| {lo:.2f}-{min(hi, 1):.2f} | {len(sel)} | " + " | ".join(cells) + " |")
    D = decisions(P)
    JD = J + [("loop", "the loop's own call")]

    def rd(x, k):
        if k == "loop":
            return float(x["accepted"] == (x["cand"]["aln"] > x["base"]["aln"]))
        return right(x["cand"], x["base"], k)

    def table(title, key, groups):
        T = [f"## {title}", "", f"| {key} | decisions | edit truly better | " + " | ".join(n for _, n in JD) + " |",
             "|---|---|---|" + "---|" * len(JD)]
        for lab, f in groups:
            sel = [x for x in D if f(x)]
            cells = []
            for k, _ in JD:
                v = [y for y in (rd(x, k) for x in sel) if y is not None]
                cells.append(f"{np.mean(v):.0%}" if v else "")
            better = np.mean([x["cand"]["aln"] > x["base"]["aln"] for x in sel]) if sel else 0
            T.append(f"| {lab} | {len(sel)} | {better:.0%} | " + " | ".join(cells) + " |")
        return T + [""]
    L += ["", f"## 3. The loops' real decisions (program kept so far vs that round's edit; {len(D)} decisive, "
          f"{len({x['run'] for x in D})} runs, {len({x['base']['part'] for x in D})} parts)", ""]
    L += table("3a. By edits kept before this round", "kept before",
               [(str(k), lambda x, k=k: x["kept_before"] == k) for k in range(3)] + [("3+", lambda x: x["kept_before"] >= 3),
                                                                                    ("all", lambda x: True)])
    L += table("3b. By round", "round", [(str(r), lambda x, r=r: x["round"] == r) for r in range(1, 7)] + [("all", lambda x: True)])
    L += table("3c. By the loop's own judge", "loop judged by",
               [(k, lambda x, k=k: x["kind"] == k) for k in ("camera gate", "outline (free pose)", "depth box")])
    md = "\n".join(L)
    (HERE / "summary.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
