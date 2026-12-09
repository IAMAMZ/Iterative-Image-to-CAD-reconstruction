"""Replay the old judge (outline + depth at the estimated, consistency-picked cameras: geo_accept, signal "both",
no view weights) on the boxsil run's edits, next to the box / outline weightings, on the same decisive calls.

Each program of runs/*_boxsil_part* is re-rendered at the target's estimated cameras (the run itself rendered at
free poses), compared with the photos (compare.py), and every logged (current program, edit) pair is judged.
True answer: aln (results/dbjudge/scores_boxsil.csv) rises by more than TIE.

    python results/boxsil/oldjudge_replay.py   -> oldjudge.md, oldjudge.csv
"""
import csv
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).parent
TIE = 0.02
T = ROOT / "data/generated/targets/realcad_test50_v2_pc"


def report(args):
    stl, part = args
    import trimesh
    import layout
    from compare import compare
    from generate_solid import render_mesh
    from rig import load_rig_for
    tdir = T / part
    src = Path(stl).parent
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        info = json.loads(layout.info(src).read_text())
        norm = json.loads(layout.info(tdir).read_text())["normalization"]
        render_mesh(trimesh.load(stl, force="mesh"), d, load_rig_for(tdir), norm, info)
        rep = compare(tdir, d, d / "diff")
    return rep


def main():
    from geo_check import geo_accept
    A = {}
    with open(ROOT / "results/dbjudge/scores_boxsil.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            A[str(Path(r["path"]).resolve())] = float(r["aln"])
    pairs = []
    for run in sorted(ROOT.glob("runs/*_boxsil_part*")):
        for geo in sorted(run.glob("parts/*/geo")):
            if not (geo / "result.json").exists():
                continue
            pid = geo.parent.name
            cur = (geo.parent / "init" / "solid.stl").resolve()
            for l in (geo / "log.jsonl").read_text().splitlines():
                x = json.loads(l)
                if x["round"] == 0 or x.get("status") != "ok":
                    continue
                new = (next(geo.glob(f"round_{x['round']:02d}_*")) / "solid.stl").resolve()
                pairs.append({"part": pid, "round": x["round"], "cur": cur, "new": new, "kept": bool(x.get("accepted"))})
                if x.get("accepted"):
                    cur = new
    keys = list(dict.fromkeys((str(p[k]), p["part"]) for p in pairs for k in ("cur", "new")))
    with ProcessPoolExecutor(5) as ex:
        R = dict(zip(keys, ex.map(report, keys)))
    rows = []
    for p in pairs:
        keep, d = geo_accept(R[(str(p["cur"]), p["part"])], R[(str(p["new"]), p["part"])], None, signal="both")
        true = A[str(p["new"])] - A[str(p["cur"])]
        rows.append({"part": p["part"], "round": p["round"], "true": round(true, 4), "boxsil_kept": p["kept"],
                     "old_keep": keep, "old_gain": round(d["gain"], 4), "old_reason": d["reason"]})
    with open(HERE / "oldjudge.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = [r for r in rows if abs(r["true"]) > TIE]
    b = [r for r in n if r["true"] > 0]
    wr = [r for r in n if r["true"] < 0]
    L = ["# Old judge (outline + depth, estimated cameras) replayed on the boxsil run's edits", "",
         f"{len(rows)} edits, {len(n)} decisive (aln changes by more than {TIE}).", "",
         "| judge | calls right | better kept | worse rejected | kept overall |", "|---|---|---|---|---|"]
    for k, name in (("old_keep", "outline + depth, estimated cameras (old)"), ("boxsil_kept", "box + 2 × outline (ran)")):
        right = sum(r[k] == (r["true"] > 0) for r in n)
        L.append(f"| {name} | {right}/{len(n)} ({right / len(n):.1%}) | {sum(r[k] for r in b)}/{len(b)} | "
                 f"{sum(not r[k] for r in wr)}/{len(wr)} | {sum(r[k] for r in rows)}/{len(rows)} |")
    md = "\n".join(L) + "\n"
    (HERE / "oldjudge.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
