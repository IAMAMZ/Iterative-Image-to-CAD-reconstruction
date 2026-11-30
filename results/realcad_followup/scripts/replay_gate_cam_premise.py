"""Replay the gate on every rc_cam/geo edit (GT poses) from the saved renders: silhouette-only
(as run) vs silhouette + depth. Same anchor and candidate states as the run. Labels from
results/realcad/judge_vs_gate (3D IoU change). Read-only. args: repo"""
import csv
import glob
import json
import sys
from collections import Counter
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo))
import compare  # noqa: E402
from geo_check import geo_accept  # noqa: E402

A = repo / "pdfs/iterative-cad-data_2026-11-29"
TG = A / "data/generated/targets/realcad_test50_gt"
labels = {(r["run"], r["part"], int(r["round"])): r for r in
          csv.DictReader(open(repo / "results/realcad/judge_vs_gate/judge_vs_gate.csv"))
          if r["config"] == "rc_cam/premise"}
_tv = {}


def report(target, cand):
    if target not in _tv:
        _tv[target] = compare.load_views(target)[0]
    tv, cv = _tv[target], compare.load_views(cand)[0]
    out = {}
    for v in tv:
        mt, dt = tv[v]
        mc, dc = cv[v]
        g, s = compare.depth_alignment(mt, dt, mc, dc, "none")   # GT depth: metric, no fit
        out[v] = compare.view_metrics(mt, dt, mc, dc, shift=s, gain=g)
    return {"views": out}


def scored_dir(arm_dir, row):
    """The state the gate judged: the mask-fitted version when the fit was used."""
    d = arm_dir / Path(row["dir"]).name
    mf = row.get("mask_fit") or {}
    return d / "mask_fit" if mf.get("kept") and (d / "mask_fit" / "solid.stl").exists() else d


res = Counter()
n = 0
for log in sorted(glob.glob(str(A / "runs/2026-11-29_rc_cam_part*/parts/*/premise/log.jsonl"))):
    log = Path(log)
    arm = log.parent
    part, run = arm.parent.name, arm.parents[2].name
    rows = [json.loads(l) for l in open(log)]
    init = arm.parent / "init"
    fit0 = arm / "init_fit"
    base = fit0 if (fit0 / "solid.stl").exists() and (rows[0].get("mask_fit") or {}).get("kept") else init
    for r in rows[1:]:
        if r.get("status") != "ok":
            continue
        new = scored_dir(arm, r)
        lab = labels.get((run, part, r["round"]))
        try:
            rb, rn = report(TG / part, base), report(TG / part, new)
        except Exception as e:  # noqa: BLE001
            res["error"] += 1
            continue
        k_mask, _ = geo_accept(rb, rn, signal="mask")
        k_both, _ = geo_accept(rb, rn, signal="both")
        logged = bool(r.get("geo_decision"))
        res["mask_matches_log"] += k_mask == logged
        n += 1
        if lab and lab["label"] in ("beneficial", "harmful"):
            good = lab["label"] == "beneficial"
            k_judge = r.get("vlm_decision")
            if k_judge is not None:
                res["judge_correct"] += bool(k_judge) == good
                res["judge_helpful_rejected"] += good and not k_judge
                res["judge_harmful_kept"] += (not good) and bool(k_judge)
            for name, k in (("mask", k_mask), ("both", k_both)):
                res[f"{name}_correct"] += k == good
                res[f"{name}_helpful_rejected"] += good and not k
                res[f"{name}_harmful_kept"] += (not good) and k
            res["helpful"] += good
            res["harmful"] += not good
        if r.get("accepted"):
            base = new
dec = res["helpful"] + res["harmful"]
print(f"{n} built edits replayed; silhouette-only replay matches the logged decision on "
      f"{res['mask_matches_log']}/{n}; errors {res['error']}")
for name, lab in (("mask", "silhouette only (shadow)"), ("both", "silhouette + depth"), ("judge", "VLM judge (as run)")):
    print(f"{lab:26s} correct {res[name + '_correct'] / dec:.0%} | helpful rejected "
          f"{res[name + '_helpful_rejected'] / res['helpful']:.0%} | harmful kept "
          f"{res[name + '_harmful_kept'] / res['harmful']:.0%}   (decisive edits: {dec})")
