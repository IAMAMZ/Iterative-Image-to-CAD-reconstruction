"""Add today's depth-box loop programs (results/dbjudge: dbjudge, dbjudge2, dbjudge42) to the judge benchmark,
scored by every judge: sil_any, sil_face, depthbox (fixed sizes), relief (data/judge_bench.judge, lightest
search) and the depth chamfer variants (data/chamfer_judge.judge). Programs with aln = 0 (not watertight, so
not scorable) are left out.

    python results/judge_bench/extend.py [jobs]     # -> new_programs.csv
"""
import csv
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))

SRC = [("scores.csv", "loop dbjudge"), ("scores_dbjudge2.csv", "loop dbjudge2"), ("scores_dbjudge42.csv", "loop dbjudge42")]


def work(p):
    import chamfer_judge as cj
    import judge_bench as jb
    r = jb.judge(p)
    if r.get("note"):
        return r
    c = cj.judge(p)
    return {**r, **{k: c.get(k) for k in cj.V}, "note": c.get("note", "")}


def main():
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    progs = []
    for f, src in SRC:
        for r in csv.DictReader(open(ROOT / "results" / "dbjudge" / f, encoding="utf-8")):
            if float(r["aln"]) > 0:
                progs.append({"part": r["part"], "path": r["path"], "aln": float(r["aln"]), "source": src})
    progs.sort(key=lambda p: p["part"])
    print(f"{len(progs)} programs", flush=True)
    from concurrent.futures import ProcessPoolExecutor
    rows = []
    with ProcessPoolExecutor(jobs) as ex:
        for i, r in enumerate(ex.map(work, progs, chunksize=4)):
            rows.append(r)
            if (i + 1) % 50 == 0:
                print(f"[{i + 1}/{len(progs)}]", flush=True)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(HERE / "new_programs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
