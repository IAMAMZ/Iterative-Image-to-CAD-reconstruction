"""The depth-box judge with the fixed depth sizes (no 2 % trim; results/depth_box/tune.md) on the pair benchmark,
and with each part's TRUE shape added as a program (aln = 1), so the judge must also rank the truth above
every program - the case the live loop hit (near-perfect one-shots of thin plates were judged worse than
thinner edits; results/dbjudge/README.md).

    python results/judge_bench/rebox.py      # -> results/judge_bench/rebox.md, rebox.csv
"""
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
from judge_bench import TG, pair_acc  # noqa: E402


def part_job(args):
    import trimesh
    import depth_box as db
    part, paths = args
    sz = {"old": db.target_sizes(TG / part, q=2.0)[0], "new": db.target_sizes(TG / part, q=0.0)[0]}
    out = {}
    for p in paths + [str(TG / part / "gt.stl")]:
        _, ext = trimesh.bounds.oriented_bounds(np.asarray(trimesh.load(p, force="mesh").vertices, float))
        e = np.sort(ext)[::-1]
        out[p] = {k: (None if s is None else float(db.box_iou(e, s))) for k, s in sz.items()}
    return part, out


def main():
    rows = [r for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")) if not r.get("note")]
    by = defaultdict(list)
    for r in rows:
        by[r["part"]].append(r["path"])
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        res = dict(ex.map(part_job, by.items()))
    progs = []
    for r in rows:
        s = res[r["part"]][r["path"]]
        progs.append({"part": r["part"], "path": r["path"], "aln": float(r["aln"]), "source": r["source"],
                      "box_old": s["old"], "box_new": s["new"]})
    for part in by:
        g = str(TG / part / "gt.stl")
        s = res[part][g]
        progs.append({"part": part, "path": g, "aln": 1.0, "source": "GT", "box_old": s["old"], "box_new": s["new"]})
    with open(HERE / "rebox.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(progs[0]))
        w.writeheader()
        w.writerows(progs)
    loop = {p["part"] for p in progs if p["source"].startswith("loop")}
    sets = {"8 loop parts": lambda p: p["part"] in loop, "42 one-shot-only parts": lambda p: p["part"] not in loop}
    L = ["# Depth-box judge: old sizes (2 % trim) vs fixed sizes (no trim), and with the true shape added", "",
         __doc__.split("\n\n")[0].replace("\n", " "), "",
         "Pair accuracy as in README.md (decisive pairs, |aln gap| > 0.02, mean over parts).", "",
         "| parts | programs | old sizes | fixed sizes | old, + true shape | fixed, + true shape |", "|---|---|---|---|---|---|"]
    for lab, f in sets.items():
        a = [p for p in progs if f(p) and p["source"] != "GT"]
        b = [p for p in progs if f(p)]
        c = [pair_acc(a, "box_old"), pair_acc(a, "box_new"), pair_acc(b, "box_old"), pair_acc(b, "box_new")]
        L.append(f"| {lab} | {len(a)} | " + " | ".join(f"{x[0]:.1%} ({x[2]} pairs)" for x in c) + " |")
    L += ["", "## Is the true shape ranked first? (share of the part's programs it beats; 100% = ranked first)", "",
          "| part | programs | true shape beats (old) | (fixed) | true shape's score old / fixed | best program's score old / fixed |",
          "|---|---|---|---|---|---|"]
    first = {"box_old": [], "box_new": []}
    for part in sorted(loop):
        ps = [p for p in progs if p["part"] == part and p["source"] != "GT"]
        g = next(p for p in progs if p["part"] == part and p["source"] == "GT")
        cells = []
        for k in ("box_old", "box_new"):
            share = np.mean([g[k] > p[k] for p in ps])
            first[k].append(share)
            cells.append(f"{share:.0%}")
        L.append(f"| {part} | {len(ps)} | {cells[0]} | {cells[1]} | {g['box_old']:.3f} / {g['box_new']:.3f} | "
                 f"{max(p['box_old'] for p in ps):.3f} / {max(p['box_new'] for p in ps):.3f} |")
    allf = {k: [] for k in first}
    for part in by:
        ps = [p for p in progs if p["part"] == part and p["source"] != "GT"]
        g = next(p for p in progs if p["part"] == part and p["source"] == "GT")
        for k in allf:
            allf[k].append(np.mean([g[k] > p[k] for p in ps]))
    L += [f"| **mean, 8 loop parts** | | {np.mean(first['box_old']):.0%} | {np.mean(first['box_new']):.0%} | | |",
          f"| **mean, all {len(by)} parts** | | {np.mean(allf['box_old']):.0%} | {np.mean(allf['box_new']):.0%} | | |"]
    md = "\n".join(L) + "\n"
    (HERE / "rebox.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
