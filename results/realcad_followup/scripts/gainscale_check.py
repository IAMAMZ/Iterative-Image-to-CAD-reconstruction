"""Same edits, both gate scores: how much smaller is the depth-only gain than the both gain?
Read-only: loads saved depth maps, writes nothing into the repo."""
import glob, json, sys
from pathlib import Path
import numpy as np
from compare import load_views, view_metrics
from geo_check import geo_score, geo_accept

ROOT = Path(".")
_tv, _cv = {}, {}
def rep(tdir, cdir):
    if str(tdir) not in _tv: _tv[str(tdir)] = load_views(tdir)[0]
    if str(cdir) not in _cv:
        cv = load_views(cdir)[0]; tv = _tv[str(tdir)]
        _cv[str(cdir)] = {"views": {v: view_metrics(*tv[v], *cv[v]) for v in tv}}
    return _cv[str(cdir)]

rows = []
for run in sorted(glob.glob("runs/2026-11-27_abl_*")):
    cfg = json.load(open(f"{run}/config.json"))
    if cfg.get("patience", 0) or cfg.get("gate", "on") != "on" or cfg.get("arm", "geo") not in ("geo", "main"): continue
    for log in glob.glob(f"{run}/parts/*/*/log.jsonl"):
        arm_dir = Path(log).parent; part = arm_dir.parent.name
        if arm_dir.name == "init": continue
        tdir = Path(cfg["targets"][part]) if part in cfg.get("targets", {}) else None
        if tdir is None:
            tdir = Path(f"data/generated/targets/fusion360/{part}")
        base = arm_dir.parent / "init"
        for r in (json.loads(l) for l in open(log)):
            if r.get("round", 0) < 1 or not r.get("dir"): continue
            new = arm_dir / Path(r["dir"]).name
            if not (new / "internal" / "depth.npz").exists(): continue
            a, b = rep(tdir, base), rep(tdir, new)
            g = {s: geo_score(b, signal=s) - geo_score(a, signal=s) for s in ("both", "depth", "mask")}
            s_ = cfg.get("geo_signal", "both"); s_ = s_ if cfg.get("gate_signal", "same") == "same" else cfg["gate_signal"]
            k_, _ = geo_accept(a, b, signal=s_)
            rows.append({"run": Path(run).name[11:], "part": part, "round": r["round"],
                         "acc": bool(r.get("accepted")), "logged": r.get("geo_gain"), **g,
                         "keep_now": bool(k_), "keep_logged": r.get("geo_decision")})
            if r.get("accepted"): base = new

R = rows
kk = [x for x in R if x["keep_logged"] is not None]
print(f"gate decision recomputed with today's defaults vs logged: {sum(x['keep_now'] == x['keep_logged'] for x in kk)}/{len(kk)} agree")
sig = {"abl_depth_only": "depth", "abl_depth_only_part2": "depth", "abl_mask_only": "mask",
       "abl_mask_only_part2": "mask"}
chk = [abs(x["logged"] - x[sig.get(x["run"], "both")]) for x in R if x["logged"] is not None]
print(f"{len(R)} built edits; recomputed vs logged gain, max |diff| = {max(chk):.2e}")
gb = np.array([x["both"] for x in R]); gd = np.array([x["depth"] for x in R])
m = np.abs(gb) > 1e-4
ratio = np.abs(gd[m]) / np.abs(gb[m])
print(f"|gain_depth| / |gain_both| on the same edit: median {np.median(ratio):.3f}, "
      f"IQR [{np.percentile(ratio,25):.3f}, {np.percentile(ratio,75):.3f}]")
print(f"median |gain|: both {np.median(np.abs(gb)):.4f}  depth {np.median(np.abs(gd)):.4f}  "
      f"ratio {np.median(np.abs(gd))/np.median(np.abs(gb)):.3f}")
inc_b = np.mean(np.abs(gb) <= 1e-3)
print(f"inconclusive share, both @1e-3: {inc_b:.1%}")
for s in (1.0, 0.5, 0.3, 0.2, 0.1):
    print(f"  depth @ {s:>3}x1e-3: inconclusive {np.mean(np.abs(gd) <= s*1e-3):.1%}, "
          f"kept-by-gain {np.mean(gd > s*1e-3):.1%}  (both kept-by-gain {np.mean(gb > 1e-3):.1%})")
json.dump(R, open(sys.argv[1], "w"))
