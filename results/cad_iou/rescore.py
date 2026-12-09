"""Rescore past RealCAD programs with the CAD-solid IoU (data/cad_iou.py).

Every program that scored aln = 0 (mesh not watertight) is rescored on its solid; a random sample of the others is
rescored too, to check that the CAD IoU equals the mesh IoU where both work. -> cad_scores.csv
    python results/cad_iou/rescore.py [n_check]
"""
import csv, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
HERE = Path(__file__).parent
CSVS = ["results/boxsil/scores.csv", "results/dbjudge/scores.csv", "results/dbjudge/scores_boxsil.csv",
        "results/dbjudge/scores_dbjudge2.csv", "results/dbjudge/scores_dbjudge42.csv", "results/vlmjudge/scores.csv",
        "results/camfree/scores.csv", "results/gtpose/scores_gtpose_old.csv", "results/gtpose/scores_gtpose_new.csv",
        "results/gtpose/scores_gtfree_old.csv"]
key = lambda p: os.path.normcase(os.path.abspath(p))


def one(a):
    from cad_iou import aln_cad
    p, part, old = a
    try:
        r = aln_cad(p, part)
    except Exception as e:  # noqa: BLE001
        r = {"aln_cad": None, "status": f"error {type(e).__name__}: {e}"}
    return p, part, old, r["aln_cad"], r["status"]


def load():
    """{key(path): (path, part, mesh aln)} over all CSVS"""
    out = {}
    for f in CSVS:
        for r in csv.DictReader(open(ROOT / f)):
            out[key(r["path"])] = (r["path"], r["part"], float(r["aln"]))
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    allp = load()
    zero = [v for v in allp.values() if v[2] == 0]
    rest = sorted(v for v in allp.values() if v[2] > 0)
    random.Random(0).shuffle(rest)
    todo = zero + rest[:n]
    print(f"{len(allp)} programs, {len(zero)} with aln 0; rescoring those + {n} others", flush=True)
    with open(HERE / "cad_scores.csv", "w", newline="") as fh, ProcessPoolExecutor(int(os.environ.get("EVAL_WORKERS", 4))) as ex:
        w = csv.writer(fh)
        w.writerow(["path", "part", "aln_mesh", "aln_cad", "status"])
        for i, row in enumerate(ex.map(one, todo), 1):
            w.writerow([row[0], row[1], row[2], "" if row[3] is None else round(row[3], 4), row[4]])
            fh.flush()
            if i % 20 == 0:
                print(f"{i}/{len(todo)}", flush=True)
