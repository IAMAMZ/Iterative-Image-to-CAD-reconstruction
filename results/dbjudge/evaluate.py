"""Score the --camfree run (runs/*_dbjudge_part*): true 3D IoU after alignment (aln, realcad_eval)
of Gemini's one-shot (init), every round's edit, and the loop's final; per-round decision accuracy."""
import csv
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

import camfit_rescore as cr  # noqa: E402

HERE = Path(os.environ.get("EVAL_OUT", Path(__file__).parent))
TIE = 0.02
NAME = sys.argv[1] if len(sys.argv) > 1 else "dbjudge"   # run name: runs/*_<NAME>_part*
SUF = "" if NAME == "dbjudge" else "_" + NAME


def aln(args):
    path, part = args
    return cr.true_aln(trimesh.load(path, force="mesh"), part, Path(path).with_name("solid.step"))


def main():
    rows, skipped = [], []
    for run in sorted(ROOT.glob(f"runs/*_{NAME}_part*")):
        cfg = json.loads((run / "config.json").read_text())
        for pid in cfg["targets"]:
            geo = run / "parts" / pid / "geo"
            if not (geo / "result.json").exists():     # no valid first program: part skipped by refine.py
                skipped.append(pid)
                continue
            res = json.loads((geo / "result.json").read_text())
            log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
            cost = sum(float(r.get("cost_usd") or 0) for r in log)
            rows.append({"run": run.name, "part": pid, "init": str(run / "parts" / pid / "init" / "solid.stl"),
                         "final": str(Path(res["final_dir"]) / "solid.stl"), "log": log, "geo": geo, "cost": cost})
    paths = {}
    for r in rows:
        paths[(r["init"], r["part"])] = None
        paths[(r["final"], r["part"])] = None
        for d in r["geo"].glob("round_*"):
            if (d / "solid.stl").exists():
                paths[(str(d / "solid.stl"), r["part"])] = None
    with ProcessPoolExecutor(int(os.environ.get("EVAL_WORKERS", 10))) as ex:
        for k, v in zip(paths, ex.map(aln, paths)):
            paths[k] = v
    L = [f"# --camfree loop with the depth-box judge, 8 parts ({NAME})", "",
         "Targets `realcad_test50_v2_pc` (new SAM masks, re-run VGGT, consistency-picked cameras; no GT). Gemini 3.8 "
         "Flash writes round 0 (`init_r0/`) (results/camfree/init_r0, same as the --camfree run) and 6 edit rounds (`launch.sh`, --judge depthbox). Score: `aln` = 3D IoU after a similarity "
         "alignment to the GT CAD (analysis only).", "",
         *([f"Skipped (Gemini's first program did not build, twice): {', '.join(skipped)}.", ""] if skipped else []),
         "| part | one-shot (init) | loop final | Δ | best program seen | edits kept |", "|---|---|---|---|---|---|"]
    dec = {"n": 0, "right": 0, "b": 0, "bk": 0, "w": 0, "wr": 0, "tie": 0}
    out = []
    for r in rows:
        i, f = paths[(r["init"], r["part"])], paths[(r["final"], r["part"])]
        allv = [v for (p, part), v in paths.items() if part == r["part"] and r["run"] in p] + [i]
        kept = sum(1 for x in r["log"] if x["round"] > 0 and x.get("accepted"))
        L.append(f"| {r['part']} | {i:.3f} | {f:.3f} | {f - i:+.3f} | {max(allv):.3f} | {kept} |")
        out.append((i, f, max(allv)))
        cur = i
        for x in r["log"]:
            if x["round"] == 0 or x.get("status") != "ok":
                continue
            d = next(r["geo"].glob(f"round_{x['round']:02d}_*"))
            new = paths[(str(d / "solid.stl"), r["part"])]
            delta = new - cur
            if abs(delta) <= TIE:
                dec["tie"] += 1
            else:
                better, keep = delta > 0, bool(x.get("accepted"))
                dec["n"] += 1
                dec["right"] += keep == better
                dec["b"] += better
                dec["bk"] += better and keep
                dec["w"] += not better
                dec["wr"] += (not better) and (not keep)
            if x.get("accepted"):
                cur = new
    a = np.array(out)
    d = a[:, 1] - a[:, 0]
    L.append(f"| **mean, {len(out)}** | **{a[:, 0].mean():.3f}** | **{a[:, 1].mean():.3f}** | {d.mean():+.3f} | {a[:, 2].mean():.3f} | |")
    L += ["", f"Loop vs one-shot W/T/L (|Δ| ≤ 0.02 = tie): {(d > 0.02).sum()}/{(abs(d) <= 0.02).sum()}/{(d < -0.02).sum()}.", "",
          f"Per-round keep/reject calls (edits that change aln by more than 0.02): right {dec['right']}/{dec['n']} "
          f"({dec['right'] / max(dec['n'], 1):.0%}); truly better edits kept {dec['bk']}/{dec['b']}, truly worse "
          f"rejected {dec['wr']}/{dec['w']}; {dec['tie']} ties.", "",
          f"Gemini cost: ${sum(r['cost'] for r in rows):.2f} (round 0 not included)."]
    md = "\n".join(L) + "\n"
    (HERE / f"README{SUF}.md").write_text(md, encoding="utf-8")
    with open(HERE / f"scores{SUF}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "part", "aln"])
        w.writerows([(p, part, round(v, 4)) for (p, part), v in paths.items()])
    print(md)


if __name__ == "__main__":
    main()
