"""Old vs new judge on the synthetic main run's own decisions (teammate's 2026-11-27_abl_main + _part2,
36 Fusion 360 test parts, Hugging Face CSC2529/iterative-image-to-cad-runs).

That run was decided by the old judge (geo gate: outline IoU + capped depth error at the exact rendered cameras,
view weights on). For every logged (current program, edit) pair we score:
  old (ran)      : the run's own keep/reject
  old (replayed) : geo_accept on the stored renders, as a check that the replay matches the run
  box, outline, box + k x outline : camfree.depthbox_score, and the outline = mean mask IoU at the TRUE cameras
                   (no pose search; on photos the new judge fits the poses with sil_face_score). New judge: box + 2 x outline
  keep nothing   : the one-shot (cadrille) baseline
True answer: the logged 3D IoU vs the GT (iou3d; synthetic targets share the GT's frame) rises by more than TIE.

Inputs: data/hf_runs/runs/<run>/parts (unpacked parts.tar), targets built by data/fusion360_targets.py.
    python results/synth_judge/replay.py   -> README.md, decisions.csv, programs.csv
"""
import csv
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).parent
TIE = 0.02
RUNS = [ROOT / "data/hf_runs/runs" / r for r in ("2026-11-27_abl_main", "2026-11-27_abl_main_part2")]
T = ROOT / "data/generated/targets/fusion360"


def work(args):
    d, part = args
    import camfree
    from compare import compare
    d = Path(d)
    rep = compare(T / part, d, d / "diff_replay")
    try:
        box = camfree.depthbox_score(T / part, d)
        sil = rep["mean_iou"]            # outline at the TRUE cameras (synthetic): no pose search
    except Exception as e:
        print(part, d.name, e, flush=True)
        box = sil = None
    return rep, box, sil


def main():
    from geo_check import geo_accept
    pairs, iou, skipped = [], {}, []
    for run in RUNS:
        for geo in sorted(run.glob("parts/*/geo")):
            part = geo.parent.name
            w = json.loads((geo.parent / "internal/view_weights.json").read_text())
            log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
            if log[0].get("iou3d") is None:     # 3D IoU never computed for this part: no true answer
                skipped.append(part)
                continue
            cur = geo.parent / "init"
            iou[str(cur)] = log[0]["iou3d"]
            for x in log[1:]:
                if x.get("status") != "ok":
                    continue
                new = geo / x["dir"]
                iou[str(new)] = x["iou3d"]
                pairs.append({"part": part, "round": x["round"], "cur": str(cur), "new": str(new), "w": w,
                              "ran": bool(x["accepted"])})
                if x["accepted"]:
                    cur = new
    keys = list(dict.fromkeys((p[k], p["part"]) for p in pairs for k in ("cur", "new")))
    import pickle
    cache = HERE / "scores.pkl"
    S = pickle.loads(cache.read_bytes()) if cache.exists() else {}
    todo = [k for k in keys if k not in S]
    with ProcessPoolExecutor(5) as ex:
        S.update(zip(todo, ex.map(work, todo)))
    cache.write_bytes(pickle.dumps(S))
    rows = []
    for p in pairs:
        (r0, b0, s0), (r1, b1, s1) = S[(p["cur"], p["part"])], S[(p["new"], p["part"])]
        keep, _ = geo_accept(r0, r1, p["w"], signal="both")
        ok = None not in (b0, b1, s0, s1)
        rows.append({"part": p["part"], "round": p["round"], "true": None if None in (iou[p["new"]], iou[p["cur"]]) else iou[p["new"]] - iou[p["cur"]],
                     "ran": p["ran"], "old_replay": keep, "dbox": b1 - b0 if ok else None,
                     "dsil": s1 - s0 if ok else None})
    with open(HERE / "decisions.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    with open(HERE / "programs.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["dir", "part", "iou3d", "box", "sil_face"])
        wr.writerows([(k[0], k[1], iou[k[0]], v[1], v[2]) for k, v in S.items()])

    rows = [r for r in rows if r["dbox"] is not None and r["true"] is not None]
    n = [r for r in rows if abs(r["true"]) > TIE]
    better = [r for r in n if r["true"] > 0]
    worse = [r for r in n if r["true"] < 0]
    judges = [("keep nothing (one-shot)", lambda r: False),
              ("old judge, as it ran (outline + depth, exact cameras)", lambda r: r["ran"]),
              ("old judge, replayed", lambda r: r["old_replay"]),
              ("box only", lambda r: r["dbox"] > 0),
              ("outline only", lambda r: r["dsil"] > 0)]
    judges += [(f"box + {k:g} × outline" + (" (new judge)" if k == 2 else ""),
                (lambda k: lambda r: r["dbox"] + k * r["dsil"] > 0)(k)) for k in (0.5, 1, 2, 3, 5)]
    L = ["# Old vs new judge on the synthetic main run's decisions", "", __doc__.split("\nInputs")[0], "",
         f"{len(rows)} judged edits in {36 - len(skipped)} parts (left out, no 3D IoU logged: {', '.join(skipped)}), {len(n)} decisive (3D IoU moves by more than {TIE}): "
         f"{len(better)} better, {len(worse)} worse.", "",
         "| judge | calls right | better edits kept | worse edits rejected | kept overall |", "|---|---|---|---|---|"]
    for name, f in judges:
        right = sum(f(r) == (r["true"] > 0) for r in n)
        L.append(f"| {name} | {right}/{len(n)} ({right / len(n):.1%}) | {sum(f(r) for r in better)}/{len(better)} | "
                 f"{sum(not f(r) for r in worse)}/{len(worse)} | {sum(f(r) for r in rows)}/{len(rows)} |")
    agree = sum(r["ran"] == r["old_replay"] for r in rows)
    L += ["", f"Replay matches the run's own decision on {agree}/{len(rows)} edits."]
    md = "\n".join(L) + "\n"
    (HERE / "README.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
