"""The paper's image-only table (aligned IoU strict [95% CI] / repair, target-frame IoU, unit-cube IoU, Chamfer,
$/part) with the new judge's row, all from the paper's evaluator (realcad_eval.py) on the same parts.
Paper rows: results/realcad/{,repaired/}realcad_eval.csv (rc_img). Ours: results/paperstart/eval{,_repaired}/.
    python results/paperstart/paper_table.py   -> README_paper_table.md"""
import csv
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PREF = ["paperstart_extra/geo", "paperstart_rest2/geo", "paperstart_rest/geo", "paperstart_emptyhull/geo", "paperstart/geo"]


def load(f, configs, stage):
    out = {}
    fs = [f] if not isinstance(f, list) else f
    for r in (r for x in fs for r in csv.DictReader(open(x, encoding="utf-8"))):
        if r["config"] in configs and r["stage"] == stage and r["status"] == "ok":
            k = r["part"]
            if k not in out or configs.index(r["config"]) < configs.index(out[k]["config"]):
                out[k] = r
    return out


f = lambda r, k: float(r[k]) if r.get(k) not in (None, "", "None") else np.nan
rng = np.random.default_rng(0)


def ci(x):
    b = rng.choice(x, (10000, len(x))).mean(1)
    return f"{x.mean():.3f} [{np.quantile(b, .025):.3f}, {np.quantile(b, .975):.3f}]"


P0, P1 = ROOT / "results/realcad/realcad_eval.csv", ROOT / "results/realcad/repaired/realcad_eval.csv"
O0 = [HERE / "eval/realcad_eval.csv", HERE / "eval_extra/realcad_eval.csv"]
O1 = [HERE / "eval_repaired/realcad_eval.csv", HERE / "eval_extra_repaired/realcad_eval.csv"]
ours_final = load(O0, PREF, "final")
parts = sorted(ours_final)
rows = [("Flash one-shot, before the mask fit (paper)", P0, P1, ["rc_img/geo"], "init"),
        ("Round 0, after the mask fit (paper)", P0, P1, ["rc_img/geo"], "round0"),
        ("VLM judge, final (paper)", P0, P1, ["rc_img/premise"], "final"),
        ("Ours, final (paper: silhouette gate)", P0, P1, ["rc_img/geo"], "final"),
        ("**New judge (boxsil), final** (from the paper's one-shot)", O0, O1, PREF, "final")]
L = [f"# The paper's image-only table with the new judge ({len(parts)} parts)", "",
     "All rows scored by the paper's evaluator (`realcad_eval.py`) on the same parts; repair = `--repair`. The new "
     "judge starts from the paper's one-shot programs, on the paper's VGGT data with consistency-picked cameras. "
     "Chamfer = median aligned OpenRealCAD Chamfer. $/part = the run's model cost per part (ours: the loop, plus "
     "the paper's one-shot cost).", "",
     "| Method | n | Aligned IoU, strict [95% CI] | Aligned IoU, repair | Target-frame IoU (strict / repair) | "
     "Unit-cube IoU | Chamfer | $/part |", "|---|---|---|---|---|---|---|---|"]
oneshot_cost = None
for lab, a, b, cfg, st in rows:
    s, r = load(a, cfg, st), load(b, cfg, st)
    ids = [p for p in parts if p in s and p in r]
    al = np.array([f(s[p], "iou_aln") for p in ids]); ar = np.array([f(r[p], "iou_aln") for p in ids])
    rg = np.nanmean([f(s[p], "iou_reg") for p in ids]); rr = np.nanmean([f(r[p], "iou_reg") for p in ids])
    cu = np.nanmean([f(s[p], "iou_cad") for p in ids]); cd = np.nanmedian([f(s[p], "orc_aln") for p in ids])
    cost = np.nanmean([f(s[p], "cost_usd") for p in ids])
    if st == "init":
        oneshot_cost = cost
    if a == O0:
        cost += oneshot_cost
    L.append(f"| {lab} | {len(ids)} | {ci(al)} | {ar.mean():.3f} | {rg:.3f} / {rr:.3f} | {cu:.3f} | {cd:.4f} | ${cost:.2f} |")
(HERE / "README_paper_table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
