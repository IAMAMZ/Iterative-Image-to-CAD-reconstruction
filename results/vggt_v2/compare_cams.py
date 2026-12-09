"""Old VGGT cameras (test50, run on the 2026-11-19 masks) vs new (test50_v2, run on the current masks),
classed against the GT-fit cameras modulo the part's symmetries (as data/realcad_input_check.py)."""
import json, os, sys
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
from collections import Counter
from pathlib import Path
import numpy as np, trimesh
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import pose_consistency as pc  # noqa: E402
RC = ROOT / "data" / "realcad"
ids = [l.split("/")[-1] for l in (RC / "test50" / "ids.txt").read_text().split()]
rows, L = [], ["| part | old views | old class | old err | new views | new class | new err | new flag |", "|---|---|---|---|---|---|---|---|"]
for p in ids:
    gt = json.loads((RC / "test50_gt" / "poses" / f"{p}.json").read_text())
    m = trimesh.load(RC / "test50" / "meshes" / f"{p}.stl", force="mesh")
    m.apply_translation(-np.asarray(gt["centre"])); m.apply_scale(gt["scale"])
    sym = pc.symmetry_group(np.asarray(trimesh.sample.sample_surface(m, 20000, seed=0)[0]))
    r = {"part": p}
    for tag, split in (("old", "test50"), ("new", "test50_v2")):
        v = json.loads((RC / split / "poses" / f"{p}.json").read_text())
        keys = [k for k in v["views"] if k in gt["views"]]
        r[tag + "_n"] = len(keys)
        r[tag + "_flag"] = v["quality"]["flag"]
        if len(keys) < 2:
            r[tag], r[tag + "_err"] = "1 view", None
        else:
            c, raw, sy = pc.classify(pc.cams_of(v, keys), pc.cams_of(gt, keys), sym)
            r[tag], r[tag + "_err"] = c, sy
    rows.append(r)
    L.append(f"| {p} | {r['old_n']} | {r['old']} | {r['old_err']} | {r['new_n']} | {r['new']} | {r['new_err']} | {r['new_flag']} |")
co, cn = Counter(r["old"] for r in rows), Counter(r["new"] for r in rows)
tr = Counter((r["old"], r["new"]) for r in rows)
S = ["# VGGT re-run on the current SAM masks (test50_v2) vs the original run (test50)", "",
     "Classes vs the GT-fit cameras modulo the part's symmetries (good <= 30 deg pair error; aliased = good once a view "
     "may be turned by a symmetry; wrong otherwise). err = worst pair error modulo symmetries, deg.", "",
     "| run | good | aliased | wrong | 1 view |", "|---|---|---|---|---|",
     f"| old (2026-11-19 masks) | {co['good']} | {co['aliased']} | {co['wrong']} | {co['1 view']} |",
     f"| new (current masks) | {cn['good']} | {cn['aliased']} | {cn['wrong']} | {cn['1 view']} |", "",
     "Transitions (old -> new): " + ", ".join(f"{a} -> {b}: {n}" for (a, b), n in sorted(tr.items()) if a != b), ""]
(Path(__file__).parent / "compare_cams.md").write_text("\n".join(S + L) + "\n", encoding="utf-8")
print("\n".join(S))
