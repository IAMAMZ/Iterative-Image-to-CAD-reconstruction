"""How many test50 parts would refine.py --handover judge send to the VLM judge? (no Gemini)
Rule (refine.py): no view weight >= geo_check.TRUSTED (0.5); weights from view_weights.py, fresh (no cache).
Camera classes (good/aliased/wrong, GT-fit cameras + symmetries) are for analysis only."""
import csv, os, sys
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from view_weights import view_weights  # noqa: E402
from geo_check import TRUSTED  # noqa: E402

T = ROOT / "data" / "generated" / "targets"
SETS = [("VGGT, old run", "realcad_test50", "results/pose_consistency/scores.csv", "vggt"),
        ("VGGT, new run", "realcad_test50_v2", "results/pose_consistency_v2/scores.csv", "vggt"),
        ("picked (new run)", "realcad_test50_v2_pc", "results/pose_consistency_v2/scores.csv", "picked"),
        ("GT-fit + GT depth", "realcad_test50_gt", None, None)]
import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--tol", type=float, default=0.03, help="view_weights depth tolerance (refine.py --weight-tol)")
ap.add_argument("--parts", default="data/realcad/test50/ids.txt")
A = ap.parse_args()
ids = [l.split("/")[-1] for l in (ROOT / A.parts).read_text().split()]


def classes(path, kind):
    rows = list(csv.DictReader(open(ROOT / path, encoding="utf-8")))
    out = {}
    for p in ids:
        rs = [r for r in rows if r["part"] == p]
        if not rs:
            out[p] = "1 view"
        elif kind == "vggt":
            out[p] = next(r["class"] for r in rs if r["kind"] == "vggt")
        else:
            out[p] = min((r for r in rs if r["kind"] == "refined"), key=lambda r: float(r["score"]))["class"]
    return out


res = {}
for name, d, sc, kind in SETS:
    cls = classes(sc, kind) if sc else {p: "gt" for p in ids}
    res[name] = {p: (not any(x >= TRUSTED for x in view_weights(T / d / p, cache=False, depth_tol=A.tol).values()), cls[p]) for p in ids}
    print(name, "done", flush=True)
L = ["# Handover check over test50 (refine.py --handover judge rule, no Gemini)", "",
     f"{len(ids)} parts ({A.parts}), depth tolerance {A.tol}. A part goes to the VLM judge when no view weight (view_weights.py) reaches {TRUSTED}. Classes use the GT "
     "(analysis only).", "",
     "| cameras | to the judge | of which good | aliased | wrong | 1 view | kept on the measured gate: good | aliased | wrong |",
     "|---|---|---|---|---|---|---|---|---|"]
for name, r in res.items():
    j = Counter(c for h, c in r.values() if h)
    k = Counter(c for h, c in r.values() if not h)
    L.append(f"| {name} | {sum(h for h, _ in r.values())}/{len(ids)} | {j['good']} | {j['aliased']} | {j['wrong']} | "
             f"{j['1 view']} | {k['good']} | {k['aliased']} | {k['wrong']} |")
L += ["", "| part | " + " | ".join(res) + " |", "|---|" + "---|" * len(res)]
for p in ids:
    L.append(f"| {p} | " + " | ".join(("**judge**" if res[n][p][0] else "geo") + f" ({res[n][p][1]})" for n in res) + " |")
md = "\n".join(L) + "\n"
(Path(__file__).parent / f"handover_all_tol{A.tol:g}_{len(ids)}.md").write_text(md, encoding="utf-8")
print(md)
