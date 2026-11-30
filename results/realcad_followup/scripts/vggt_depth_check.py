"""How good is VGGT's depth for a depth gate? Render the GT (already moved into each img
target's VGGT frame by the camera similarity) with VGGT's cameras and score it against VGGT's
masks and depth with the gate's own per-view metric (compare.view_metrics). That is what a
PERFECT shape would get: the noise floor a depth gate would have to work above.
Read-only; no API. args: repo out_csv"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

repo = Path(sys.argv[1])
sys.path.insert(0, str(repo))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

import compare  # noqa: E402
import layout  # noqa: E402
from cq_render import CQRenderer  # noqa: E402
from rig import load_rig_for, normalize, render_rig  # noqa: E402

T = repo / "data/generated/targets/realcad_test50"
parts = [l.strip() for l in (repo / "data/realcad/test50_eval.txt").read_text().split() if l.strip()]
cls = {}
for r in csv.DictReader(open(repo / "results/realcad/realcad_eval.csv")):
    if r["config"].startswith("rc_img"):
        cls[r["part"]] = (r["cam_class"], r["vggt_flag"])

rows = []
for p in parts:
    t = T / p
    if not (t / "gt.stl").exists():
        rows.append({"part": p, "note": "no gt.stl"}); continue
    info = json.loads(layout.info(t).read_text())
    rig = load_rig_for(t)
    mesh_n, _, _ = normalize(trimesh.load(t / "gt.stl", force="mesh"),
                             info["normalization"]["center"], info["normalization"]["scale"])
    with CQRenderer(rig["width"], rig["height"]) as r:
        gt_views = render_rig(r, mesh_n, rig)
    tv, _ = compare.load_views(t)
    w = {}
    vw = t / "internal" / "view_weights.json"
    for v in tv:
        tm, td = tv[v]
        _, cd, cm = gt_views[v]
        cm = cm.astype(bool)
        row = {"part": p, "view": v, "cam_class": cls.get(p, ("?", "?"))[0],
               "vggt_flag": cls.get(p, ("?", "?"))[1]}
        for mode in ("none", "shift", "scale_shift"):
            g, s = compare.depth_alignment(tm, td, cm, cd, mode)
            m = compare.view_metrics(tm, td, cm, cd, shift=s, gain=g)
            row.update({f"iou": m["iou"], f"err_{mode}": m["depth_err"],
                        f"mae_{mode}": m["depth_mae"], f"gain_{mode}": g, f"shift_{mode}": s})
        # the depth-only part: error on pixels both cover, so silhouette mismatch is excluded
        rows.append(row)
    print(p, rows[-1]["cam_class"], "iou", round(np.mean([x["iou"] for x in rows if x.get("part") == p]), 3),
          "mae", [round(x["mae_none"], 3) if x["mae_none"] is not None else None
                  for x in rows if x.get("part") == p], flush=True)

keys = sorted({k for r in rows for k in r})
with open(sys.argv[2], "w", newline="") as f:
    wr = csv.DictWriter(f, keys); wr.writeheader(); wr.writerows(rows)

# summary by camera class (per-part means, then median over parts)
by = defaultdict(lambda: defaultdict(list))
for r in rows:
    if "iou" in r:
        by[(r["cam_class"], r["part"])]["iou"].append(r["iou"])
        for mode in ("none", "shift", "scale_shift"):
            if r[f"mae_{mode}"] is not None:
                by[(r["cam_class"], r["part"])][f"mae_{mode}"].append(r[f"mae_{mode}"])
            by[(r["cam_class"], r["part"])][f"err_{mode}"].append(r[f"err_{mode}"])
        by[(r["cam_class"], r["part"])]["gain"].append(r["gain_scale_shift"])
summary = defaultdict(lambda: defaultdict(list))
for (c, p), d in by.items():
    for k, v in d.items():
        summary[c][k].append(float(np.mean(v)))
        summary["ALL"][k].append(float(np.mean(v)))
print("\nclass | parts | mask IoU | depth MAE on overlap: none / shift / scale+shift | gate depth_err: none / shift / scale+shift | fitted gain")
for c in sorted(summary):
    s = summary[c]
    med = lambda k: np.median(s[k]) if s[k] else float("nan")
    print(f"{c} | {len(s['iou'])} | {med('iou'):.3f} | {med('mae_none'):.4f} / {med('mae_shift'):.4f} / "
          f"{med('mae_scale_shift'):.4f} | {med('err_none'):.4f} / {med('err_shift'):.4f} / "
          f"{med('err_scale_shift'):.4f} | {med('gain'):.2f}")
