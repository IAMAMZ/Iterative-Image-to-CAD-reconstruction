"""Summarise programs.csv (data/freefit.py): true 3D IoU (aln) of each program raw, after the camera mask fit
the run did, and after the camera-free fit."""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ARMS = {"gtfree_vggt": "VGGT cameras", "gtfree_pc": "picked cameras", "pair_vggt_signed": "GT-fit cameras"}
rows = [r for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")) if r.get("aln_raw")]
g = defaultdict(list)
for r in rows:
    arm = r["run"].rsplit("_part", 1)[0].split("_", 1)[1]
    kind = "init (Gemini one-shot)" if r["cand"] == "init" else "edits"
    g[(arm, kind)].append(r)


def wtl(a, b, t=0.02):
    d = np.array(a) - np.array(b)
    return f"{(d > t).sum()}/{(abs(d) <= t).sum()}/{(d < -t).sum()}"


L = ["# Camera-free mask fit: offline test (no Gemini)", "",
     "Every saved program (Gemini's init and each raw edit) of the three 8-part runs, fitted two ways: the camera "
     "mask fit the run did (`mask_fit.py`, through the target's cameras; saved in the run) and the camera-free "
     "fit (`data/freefit.py`: proportions only, each view posed freely). Score: true 3D IoU after a similarity "
     "alignment to the GT CAD (`aln`; ignores overall size and position, so proportions are what count).", "",
     "| cameras | programs | n | raw | camera fit | camera-free fit | free vs camera W/T/L | free vs raw W/T/L |",
     "|---|---|---|---|---|---|---|---|"]
for arm in ARMS:
    for kind in ("init (Gemini one-shot)", "edits"):
        rs = [r for r in g.get((arm, kind), []) if r.get("aln_cam_fit")]
        if not rs:
            continue
        raw = [float(r["aln_raw"]) for r in rs]
        cam = [float(r["aln_cam_fit"]) for r in rs]
        fr = [float(r["aln_free_fit"]) for r in rs]
        L.append(f"| {ARMS[arm]} | {kind} | {len(rs)} | {np.mean(raw):.3f} | {np.mean(cam):.3f} | **{np.mean(fr):.3f}** | "
                 f"{wtl(fr, cam)} | {wtl(fr, raw)} |")
L += ["", "W/T/L: wins / ties (within 0.02) / losses. The camera fit column is the saved fitted program even "
      "when the run did not use it (its gate rejected the fit).", "",
      "| cameras | part | program | raw | camera fit | camera-free | factors |", "|---|---|---|---|---|---|---|"]
for r in sorted(rows, key=lambda r: (r["run"].rsplit("_part", 1)[0], r["part"], int(r["round"]))):
    arm = r["run"].rsplit("_part", 1)[0].split("_", 1)[1]
    L.append(f"| {ARMS[arm]} | {r['part']} | {r['cand']} | {float(r['aln_raw']):.3f} | {r.get('aln_cam_fit') or '–'} | "
             f"{float(r['aln_free_fit']):.3f} | {r['factors']} |")
md = "\n".join(L) + "\n"
(HERE / "README.md").write_text(md, encoding="utf-8")
print("\n".join(L[:14]))
