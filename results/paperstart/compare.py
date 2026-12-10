"""New judge (boxsil) from the paper's one-shots on the paper's VGGT data (consistency-picked cameras), 10 parts,
against the paper's own loops on the same parts and one-shots. -> README.md
Paper numbers: results/realcad/repaired/realcad_eval.csv (rc_img; repaired meshes, comparable with our CAD scores).
    python results/paperstart/compare.py [10|emptyhull|rest]   -> README.md / README_<set>.md"""
import csv, json, os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "data")); sys.path.insert(0, str(ROOT))
import trimesh, camfit_rescore as cr
TIE = 0.02
SET = sys.argv[1] if len(sys.argv) > 1 else "10"
SETS = {"10": "parts10.txt", "emptyhull": "parts_emptyhull.txt", "rest": "parts_rest.txt", "extra": "parts_extra.txt"}
parts = [p for k, f in SETS.items() if SET in (k, "all") for p in HERE.joinpath(f).read_text().split()]
RUN = "paperstart" if SET in ("10", "all") else f"paperstart_{SET}"   # rest: rest + rest2 (rerun of the parts a restart cut off)
P = {}
for r in csv.DictReader(open(ROOT / "results/realcad/repaired/realcad_eval.csv")):
    if r["setting"] == "realcad_test50" and r["part"] in parts:
        P[(r["config"], r["stage"], r["part"])] = float(r["iou_aln"] or 0)
def one(p):
    geo = next(g for g in sorted(ROOT.glob(f"runs/*_{RUN}*_part*/parts/{p}/geo")) if (g / "result.json").exists())
    cur = i = cr.true_aln(trimesh.load(geo.parent / "init/solid.stl", force="mesh"), p, geo.parent / "init/solid.step")
    kept, n, right = 0, 0, 0
    for x in map(json.loads, open(geo / "log.jsonl")):
        if x["round"] == 0 or x.get("status") != "ok":
            continue
        d = next(geo.glob(f"round_{x['round']:02d}_*"))
        new = cr.true_aln(trimesh.load(d / "solid.stl", force="mesh"), p, d / "solid.step")
        if abs(new - cur) > TIE:
            n += 1; right += bool(x.get("accepted")) == (new > cur)
        if x.get("accepted"):
            cur, kept = new, kept + 1
    return p, i, cur, kept, n, right


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    rows, calls = {}, [0, 0]
    with ProcessPoolExecutor(int(os.environ.get("EVAL_WORKERS", 4))) as ex:
        for p, i, cur, kept, n, right in ex.map(one, parts):
            rows[p] = (P[("rc_img/geo", "init", p)], i, P[("rc_img/geo", "final", p)], P[("rc_img/premise", "final", p)], cur, kept)
            calls[0] += n; calls[1] += right
            print(p, rows[p], flush=True)
    a = np.array([r[:5] for r in rows.values()])
    se = lambda d: d.std(ddof=1) / np.sqrt(len(d))
    wtl = lambda d: f"{(d > TIE).sum()}/{(abs(d) <= TIE).sum()}/{(d < -TIE).sum()}"
    L = [f"# New judge on the paper's data, from the paper's one-shots ({len(parts)} parts, set {SET})", "",
         "Same parts and the same starting programs as the paper's image-only runs (`runs/2026-11-29_rc_img_part*`, "
         "from the 2026-11-29 archive). Our run: current code, `--camfree --judge boxsil`, the paper's VGGT cameras and "
         "depth re-picked by cross-view consistency (`data/realcad/test50_pcpaper`), 6 rounds (`launch.sh`). Masks are "
         "the same as the paper's. Score: aln; ours on CAD solids where a mesh is open, the paper's from its repaired-mesh "
         "table. W/T/L and Δ are against the paper's one-shot.", "",
         "| | mean aln | Δ vs one-shot (± s.e.) | W/T/L |", "|---|---|---|---|",
         f"| paper's one-shot (start for all) | {a[:,0].mean():.3f} | | |"]
    for k, lab in ((2, "paper: Ours final (silhouette gate, mask fit)"), (3, "paper: VLM judge final"), (4, "**new judge (boxsil), final**")):
        d = a[:, k] - a[:, 0]
        L.append(f"| {lab} | {a[:,k].mean():.3f} | {d.mean():+.3f} ± {se(d):.3f} | {wtl(d)} |")
    d = a[:, 4] - a[:, 2]; v = a[:, 4] - a[:, 3]
    L += ["", f"New judge − paper's Ours: {d.mean():+.3f} ± {se(d):.3f} ({wtl(d)}); new judge − paper's VLM judge: "
          f"{v.mean():+.3f} ± {se(v):.3f} ({wtl(v)}).",
          f"New judge's keep/reject calls right: {calls[1]}/{calls[0]} edits that change aln by > 0.02. "
          f"One-shot rescored now: {a[:,1].mean():.3f} (paper table {a[:,0].mean():.3f}).", "",
          "| part | one-shot | paper Ours | paper VLM | new judge | kept |", "|---|---|---|---|---|---|"]
    L += [f"| {p} | {r[0]:.3f} | {r[2]:.3f} | {r[3]:.3f} | {r[4]:.3f} | {r[5]} |" for p, r in rows.items()]
    (HERE / ("README.md" if SET == "10" else f"README_{SET}.md")).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
