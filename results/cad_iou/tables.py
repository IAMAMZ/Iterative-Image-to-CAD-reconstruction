"""Past RealCAD judge results, rescored with the CAD-solid IoU (data/cad_iou.py) -> README.md tables.

Scores: aln from the per-run score CSVs (rescore.CSVS); every program that scored 0 there (mesh not watertight) gets
its CAD-solid IoU from cad_scores.csv. All 49 parts count (no part left out for a 0).
    python results/cad_iou/tables.py
"""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rescore  # noqa: E402

TIE = 0.02
key = rescore.key
S = {k: v[2] for k, v in rescore.load().items()}
CAD = {key(r["path"]): r for r in csv.DictReader(open(HERE / "cad_scores.csv"))}
fixed = 0
for k, r in CAD.items():
    if S.get(k) == 0 and r["status"] == "ok":
        S[k] = float(r["aln_cad"])
        fixed += 1
still0 = sorted({(r["part"], r["status"]) for k, r in CAD.items() if S.get(k) == 0})
PARTS = (ROOT / "results/vlmjudge/parts49.txt").read_text().split()


def loop(name, arm="geo", only=None):
    """{part: {"init", "final", "edits": [(round, cur, new, kept)]}} for runs/*_<name>_part*"""
    out = {}
    for g in sorted(ROOT.glob(f"runs/*_{name}_part*/parts/*/{arm}/result.json")):
        geo = g.parent
        part = geo.parent.name
        if part in out or (only and part not in only):
            continue
        cur = init = S[key(geo.parent / "init" / "solid.stl")]
        ed = []
        for x in map(json.loads, open(geo / "log.jsonl")):
            if x["round"] == 0 or x.get("status") != "ok":
                continue
            new = S[key(next(geo.glob(f"round_{x['round']:02d}_*")) / "solid.stl")]
            ed.append((x["round"], cur, new, bool(x.get("accepted"))))
            if x.get("accepted"):
                cur = new
        out[part] = {"init": init, "final": cur, "edits": ed}
    return out


def se(d):
    return d.std(ddof=1) / np.sqrt(len(d))


def wtl(d):
    return f"{(d > TIE).sum()}/{(abs(d) <= TIE).sum()}/{(d < -TIE).sum()}"


def calls(L):
    n = r = 0
    for v in L.values():
        for _, cur, new, kept in v["edits"]:
            if abs(new - cur) > TIE:
                n += 1
                r += kept == (new > cur)
    return f"{r / n:.0%} ({r}/{n})"


def table(title, base, loops, note=""):
    ids = [p for p in PARTS if p in base and all(p in L for L in loops.values())]
    b = np.array([base[p]["init"] for p in ids])
    rows = [f"### {title}", "", note, "", f"{len(ids)} parts.", "",
            "| | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot | calls right (edits that change aln by > 0.02) |",
            "|---|---|---|---|---|", f"| one-shot | {b.mean():.3f} | | | |"]
    fin = {}
    for name, L in loops.items():
        f = np.array([L[p]["final"] for p in ids])
        fin[name] = f
        d = f - b
        rows.append(f"| {name} | {f.mean():.3f} | {d.mean():+.3f} ± {se(d):.3f} | {wtl(d)} | {calls({p: L[p] for p in ids})} |")
    return rows, fin, ids


if __name__ == "__main__":
    box = {**loop("dbjudge42"), **loop("dbjudge2")}
    boxsil, vlm, gfold = loop("boxsil"), loop("vlmjudge", "premise"), loop("gtfree_old")
    gold, gnew = loop("gtpose_old"), loop("gtpose_new")
    L = [f"# Past RealCAD results, rescored on the CAD solids ({'2026-12-09'})", "",
         "aln was 3D IoU after a similarity alignment, by mesh booleans: 0 whenever the exported mesh was not "
         "watertight, even for a valid solid. Now the IoU is taken on the CAD solids (`data/cad_iou.py`): same "
         "alignment, OpenCASCADE booleans on the program's `solid.step` and the GT's STEP. All 49 parts count.", "",
         f"- Rescored: {fixed} programs that scored 0 (out of {len(S)} programs in the score tables). "
         f"Still 0: {len(still0)}" + (f" ({', '.join(f'{p}: {s}' for p, s in still0)})" if still0 else "") + ".",
         ]
    chk = [(float(r["aln_mesh"]), float(r["aln_cad"])) for r in CAD.values()
           if float(r["aln_mesh"]) > 0 and r["status"] == "ok"]
    if chk:
        d = np.array([c - m for m, c in chk])
        L.append(f"- Check on {len(chk)} random programs that already scored > 0: CAD − mesh IoU = {d.mean():+.4f} on "
                 f"average, at most {abs(d).max():.4f} in size: the two agree, so only the zeros change.")
    L.append("")
    t, fin, ids = table("GT-free cameras (`realcad_test50_v2_pc`), same one-shot", boxsil,
                        {"depth box loop": box, "boxsil (box + 2 × outline)": boxsil, "VLM judge": vlm,
                         "old judge (outline + depth)": gfold},
                        "Was `results/boxsil/compare.md` (45 parts), `results/vlmjudge/README.md` (45 comparable) and "
                        "`results/gtpose/README.md` (43).")
    L += t
    L += ["", "Per part, new judge (boxsil) − the others: " + "; ".join(
        f"{n} {(fin['boxsil (box + 2 × outline)'] - fin[n]).mean():+.3f} ± {se(fin['boxsil (box + 2 × outline)'] - fin[n]):.3f}"
        for n in fin if not n.startswith("boxsil")) + ".", ""]
    t, fin2, ids2 = table("GT cameras (`realcad_test50_gt_vggtdepth_v2_hullscaled`), same one-shot", gold,
                          {"old judge (outline + depth)": gold, "new judge (boxsil at the given cameras)": gnew},
                          "Was `results/gtpose/README.md` (43 parts).")
    L += t
    dn = fin2["new judge (boxsil at the given cameras)"] - fin2["old judge (outline + depth)"]
    L += ["", f"New − old, per part: {dn.mean():+.3f} ± {se(dn):.3f}, W/T/L {wtl(dn)}.", ""]
    common = [p for p in ids if p in ids2]
    ix, ix2 = [ids.index(p) for p in common], [ids2.index(p) for p in common]
    L += ["### Four settings side by side", "", f"{len(common)} parts.", "", "| | old judge | new judge | new − old |",
          "|---|---|---|---|"]
    for lab, o, n in (("GT-free cameras", fin["old judge (outline + depth)"][ix], fin["boxsil (box + 2 × outline)"][ix]),
                      ("GT cameras", fin2["old judge (outline + depth)"][ix2],
                       fin2["new judge (boxsil at the given cameras)"][ix2])):
        L.append(f"| {lab} | {o.mean():.3f} | {n.mean():.3f} | {(n - o).mean():+.3f} ± {se(n - o):.3f} |")
    ob = np.array([boxsil[p]["init"] for p in common]); og = np.array([gold[p]["init"] for p in common])
    L += ["", f"One-shots: GT-free cameras {ob.mean():.3f}, GT cameras {og.mean():.3f} "
          f"(GT − GT-free {(og - ob).mean():+.3f} ± {se(og - ob):.3f}).", ""]
    # the old judge's calls replayed on the boxsil loop's edits (results/boxsil/oldjudge.csv)
    E = {(p, r): (cur, new) for p, v in boxsil.items() for r, cur, new, _ in v["edits"]}
    n = ro = rb = 0
    for r in csv.DictReader(open(ROOT / "results/boxsil/oldjudge.csv")):
        cur, new = E[(r["part"], int(r["round"]))]
        if abs(new - cur) > TIE:
            n += 1
            ro += (r["old_keep"] == "True") == (new > cur)
            rb += (r["boxsil_kept"] == "True") == (new > cur)
    L += ["### Same edits, two judges (was `results/boxsil/oldjudge.md`)", "",
          f"The boxsil loop's edits, judged by boxsil (logged) and by the old judge (replayed): {n} edits that change "
          f"aln by > 0.02; boxsil right {rb / n:.1%}, old judge right {ro / n:.1%}.", ""]
    (HERE / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
