"""Score the VLM-judge loop (runs/*_vlmjudge_part*, --arm premise) and analyse its keep/reject calls.

For every part: aln (3D IoU after a similarity alignment to the GT, analysis only) of the one-shot (init), every
round's edit and the final. For every judged edit, three judges on the SAME (current program, candidate) pair:
  vlm    : Gemini compares the photo grid with the A/B renders (the decision the loop actually used)
  geo    : mask/depth IoU at the estimated cameras (logged by refine.py as geo_decision, not used)
  boxsil : replayed offline: keep iff Δbox + 2 × Δoutline > 0 (camfree.depthbox_score / sil_face_score)
A call is right when keep == (aln rises by more than TIE).

    python results/vlmjudge/evaluate.py      -> README_scores.md, scores.csv, decisions.csv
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
sys.path.insert(0, str(ROOT / "data"))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

import camfit_rescore as cr  # noqa: E402

HERE = Path(__file__).parent
TIE = 0.02
SIL_W = 2.0
T = ROOT / "data/generated/targets/realcad_test50_v2_pc"


def work(args):
    stl, part = args
    import camfree
    try:
        a = cr.true_aln(trimesh.load(stl, force="mesh"), part, Path(stl).with_name("solid.step"))
    except Exception:
        a = 0.0
    d = Path(stl).parent
    try:
        box = camfree.depthbox_score(T / part, d)
        sil = camfree.sil_face_score(T / part, d)
    except Exception:
        box = sil = None
    return a, box, sil


def main():
    rows, skipped = [], []
    for run in sorted(ROOT.glob("runs/*_vlmjudge_part*")):
        cfg = json.loads((run / "config.json").read_text())
        for pid in cfg["targets"]:
            arm = run / "parts" / pid / "premise"
            if not (arm / "result.json").exists():
                skipped.append(pid)
                continue
            res = json.loads((arm / "result.json").read_text())
            log = [json.loads(l) for l in (arm / "log.jsonl").read_text().splitlines()]
            rows.append({"part": pid, "init": str(run / "parts" / pid / "init" / "solid.stl"),
                         "final": str(Path(res["final_dir"]) / "solid.stl"), "log": log, "arm": arm,
                         "cost": sum(float(r.get("cost_usd") or 0) for r in log)})
    keys = []
    for r in rows:
        keys += [(r["init"], r["part"]), (r["final"], r["part"])]
        keys += [(str(d / "solid.stl"), r["part"]) for d in sorted(r["arm"].glob("round_*")) if (d / "solid.stl").exists()]
    keys = list(dict.fromkeys(keys))
    with ProcessPoolExecutor(5) as ex:
        S = dict(zip(keys, ex.map(work, keys)))

    dec, per = [], []
    for r in rows:
        p = r["part"]
        cur = r["init"]
        allv = [S[(r["init"], p)][0]]
        for x in r["log"]:
            if x["round"] == 0 or x.get("status") != "ok":
                continue
            d = next(r["arm"].glob(f"round_{x['round']:02d}_*"))
            new = str(d / "solid.stl")
            a0, b0, s0 = S[(cur, p)]
            a1, b1, s1 = S[(new, p)]
            allv.append(a1)
            bs = None if None in (b0, b1, s0, s1) else (b1 - b0) + SIL_W * (s1 - s0)
            dec.append({"part": p, "round": x["round"], "true": a1 - a0, "vlm": bool(x.get("accepted")),
                        "verdict": x.get("verdict"), "geo": x.get("geo_decision"), "boxsil": None if bs is None else bs > 0,
                        "dbox": None if bs is None else b1 - b0, "dsil": None if bs is None else s1 - s0,
                        "change_tag": x.get("change_tag")})
            if x.get("accepted"):
                cur = new
        per.append((p, S[(r["init"], p)][0], S[(r["final"], p)][0], max(allv),
                    sum(1 for x in r["log"] if x["round"] > 0 and x.get("accepted")), r["cost"]))

    with open(HERE / "scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "part", "aln", "box", "sil_face"])
        w.writerows([(k[0], k[1], *[None if v is None else round(v, 4) for v in S[k]]) for k in keys])
    with open(HERE / "decisions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dec[0]))
        w.writeheader()
        w.writerows(dec)

    a = np.array([q[1:4] for q in per])
    dd = a[:, 1] - a[:, 0]
    L = ["# VLM-judge loop (--arm premise, Gemini 3.8 Flash), scores", "",
         *([f"Skipped (no valid first program): {', '.join(skipped)}.", ""] if skipped else []),
         "| part | one-shot | loop final | Δ | best seen | kept |", "|---|---|---|---|---|---|"]
    L += [f"| {p} | {i:.3f} | {fi:.3f} | {fi - i:+.3f} | {b:.3f} | {k} |" for p, i, fi, b, k, c in per]
    L += [f"| **mean, {len(per)}** | **{a[:, 0].mean():.3f}** | **{a[:, 1].mean():.3f}** | {dd.mean():+.3f} ± "
          f"{dd.std(ddof=1) / np.sqrt(len(dd)):.3f} | {a[:, 2].mean():.3f} | |", "",
          f"Loop vs one-shot W/T/L (|Δ| ≤ {TIE} = tie): {(dd > TIE).sum()}/{(abs(dd) <= TIE).sum()}/{(dd < -TIE).sum()}.", ""]

    def acc(judge, sub):
        s = [x for x in sub if x[judge] is not None]
        n = [x for x in s if abs(x["true"]) > TIE]
        b = [x for x in n if x["true"] > 0]
        wr = [x for x in n if x["true"] < 0]
        right = sum(x[judge] == (x["true"] > 0) for x in n)
        return (f"{right}/{len(n)} ({right / max(len(n), 1):.0%}) | {sum(x[judge] for x in b)}/{len(b)} | "
                f"{sum(not x[judge] for x in wr)}/{len(wr)} | {sum(x[judge] for x in s)}/{len(s)}")

    both = [x for x in dec if x["boxsil"] is not None and x["geo"] is not None]
    L += [f"## Keep/reject calls on the same {len(both)} edits (decisive: aln changes by more than {TIE})", "",
          "| judge | right | better edits kept | worse edits rejected | kept overall |", "|---|---|---|---|---|",
          f"| VLM (used by the loop) | {acc('vlm', both)} |",
          f"| geo, estimated cameras (logged, not used) | {acc('geo', both)} |",
          f"| boxsil, replayed offline | {acc('boxsil', both)} |", ""]
    md = "\n".join(L) + "\n"
    (HERE / "README_scores.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
