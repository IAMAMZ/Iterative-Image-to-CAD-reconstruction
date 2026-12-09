"""When to stop the loop: per round (and per edits kept so far), how likely is Gemini's edit to be truly better
than the program kept so far, how often the judge keeps good / bad edits, and the realised gain of the kept
program. Uses the GT score (aln) of every program in the live runs with the fixed depth-box sizes:
dbjudge2 + dbjudge42 (judge: depth box, --box-tie 0.03) and boxsil (box + 2 x outline). All Gemini 3.8 Flash,
same starting programs. good / bad = aln change vs the kept program > +0.02 / < -0.02. Parts with a
non-watertight (aln = 0) program in that run are left out.

    python results/stopping/by_round.py   -> by_round.md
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
RUNS = [("depth box", "dbjudge2", "scores_dbjudge2.csv"), ("depth box", "dbjudge42", "scores_dbjudge42.csv"),
        ("boxsil", "boxsil", "scores_boxsil.csv")]
nc = lambda p: os.path.normcase(os.path.abspath(p))  # noqa: E731


def trajectories():
    out = []
    for judge, name, f in RUNS:
        A = {nc(r["path"]): float(r["aln"]) for r in csv.DictReader(open(ROOT / "results/dbjudge" / f, encoding="utf-8"))}
        for geo in sorted(ROOT.glob(f"runs/*_{name}_part*/parts/*/geo")):
            if not (geo / "result.json").exists():
                continue
            cur = A.get(nc(geo.parent / "init" / "solid.stl"))
            log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
            steps, kept, bad = [], 0, cur is None or cur <= 0
            for x in log:
                if x["round"] == 0:
                    continue
                d = next(iter(geo.glob(f"round_{x['round']:02d}_*")), None)
                new = A.get(nc(d / "solid.stl")) if d is not None and x.get("status") == "ok" else None
                if new is not None and new <= 0:
                    bad = True
                steps.append({"round": x["round"], "kept_before": kept, "cur": cur, "new": new,
                              "accepted": bool(x.get("accepted")) and new is not None})
                if steps[-1]["accepted"]:
                    cur, kept = new, kept + 1
            if not bad:
                out.append({"judge": judge, "part": geo.parent.name, "init": steps[0]["cur"] if steps else cur, "steps": steps})
    return out


def row(lab, S):
    ok = [s for s in S if s["new"] is not None]
    d = np.array([s["new"] - s["cur"] for s in ok])
    good, badm = d > TIE, d < -TIE
    keep = np.array([s["accepted"] for s in ok])
    gain = np.array([(s["new"] - s["cur"]) if s["accepted"] else 0.0 for s in ok])
    kg = keep[good].mean() if good.any() else np.nan
    kb = keep[badm].mean() if badm.any() else np.nan
    pos = np.where(good, d, 0).mean()
    return (f"| {lab} | {len(S)} | {len(S) - len(ok)} | {good.mean():.0%} | {badm.mean():.0%} | "
            f"{d[good].mean() if good.any() else 0:+.3f} / {d[badm].mean() if badm.any() else 0:+.3f} | "
            f"{kg:.0%} / {kb:.0%} | {gain.mean():+.4f} | {pos:+.4f} |")


HDR = ["| {k} | edits | failed (no build) | good | bad | mean size good / bad | kept: good / bad | realised gain per edit | gain per edit with a perfect judge |",
       "|---|---|---|---|---|---|---|---|---|"]


def main():
    T = trajectories()
    L = ["# When to stop: chance of a good edit by round", "", __doc__.split("\n    python")[0].replace("\n", " "), ""]
    for judge in ("depth box", "boxsil", "both"):
        TT = [t for t in T if judge == "both" or t["judge"] == judge]
        S = [s for t in TT for s in t["steps"]]
        L += [f"## {judge} ({len(TT)} parts)", "", "### By round", ""] + [h.format(k="round") for h in HDR]
        for r in range(1, 7):
            L.append(row(str(r), [s for s in S if s["round"] == r]))
        L.append(row("all", S))
        L += ["", "### By edits kept before this round", ""] + [h.format(k="kept before") for h in HDR]
        for k in range(4):
            L.append(row(str(k), [s for s in S if s["kept_before"] == k]))
        L.append(row("4+", [s for s in S if s["kept_before"] >= 4]))
        L += ["", "### Mean aln of the kept program after each round", "",
              "| after round | " + " | ".join(map(str, range(0, 7))) + " |", "|---|" + "---|" * 7]
        cur = []
        for t in TT:
            c = [t["init"]]
            for s in t["steps"]:
                c.append(s["new"] if s["accepted"] else c[-1])
            c += [c[-1]] * (7 - len(c))
            cur.append(c[:7])
        m = np.mean(cur, axis=0)
        L.append("| mean | " + " | ".join(f"{v:.3f}" for v in m) + " |")
        L.append("| gain that round | | " + " | ".join(f"{b - a:+.3f}" for a, b in zip(m[:-1], m[1:])) + " |")
        L.append("")
    md = "\n".join(L) + "\n"
    (HERE / "by_round.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
