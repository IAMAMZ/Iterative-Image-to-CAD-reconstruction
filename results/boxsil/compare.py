"""boxsil (box + 2 x outline change) vs the depth-box loop (dbjudge2 on the 7 first parts + dbjudge42 on the rest),
same starting programs, per part. Reads the per-part tables of results/dbjudge/README_{boxsil,dbjudge2,dbjudge42}.md.
Parts with aln = 0 (not watertight) in any of the three are left out.

    python results/boxsil/compare.py   -> compare.md
"""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DB = HERE.parents[0] / "dbjudge"


def table(name):
    out = {}
    for l in (DB / f"README_{name}.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (\d{8}) \| ([\d.]+) \| ([\d.]+) \| [^|]+\| ([\d.]+) \| (\d+) \|", l)
        if m:
            out[m[1]] = tuple(map(float, m.groups()[1:]))
    return out


B = table("boxsil")
D = {**table("dbjudge42"), **table("dbjudge2")}
parts = sorted(p for p in B if p in D and min(B[p][:2] + D[p][:2]) > 0)
a = np.array([[B[p][0], D[p][1], B[p][1], D[p][3], B[p][3]] for p in parts])
init, db, bs = a[:, 0], a[:, 1], a[:, 2]


def ms(d):
    return f"{d.mean():+.3f} ± {d.std(ddof=1) / np.sqrt(len(d)):.3f}"


def wtl(d):
    return f"{(d > 0.02).sum()}/{(abs(d) <= 0.02).sum()}/{(d < -0.02).sum()}"


L = ["# boxsil vs the depth-box loop, same starting programs", "", __doc__.split("\n    python")[0].replace("\n", " "), "",
     f"{len(parts)} parts (left out, aln = 0 somewhere: {', '.join(sorted(set(B) - set(parts)))}).", "",
     "| | mean aln | vs one-shot (± s.e.) | W/T/L vs one-shot | mean edits kept |", "|---|---|---|---|---|",
     f"| one-shot | {init.mean():.3f} | | | |",
     f"| depth box loop (--box-tie 0.03) | {db.mean():.3f} | {ms(db - init)} | {wtl(db - init)} | {np.mean([D[p][3] for p in parts]):.1f} |",
     f"| boxsil (box + 2 × outline) | {bs.mean():.3f} | {ms(bs - init)} | {wtl(bs - init)} | {np.mean([B[p][3] for p in parts]):.1f} |",
     "", f"boxsil − depth box, per part: {ms(bs - db)}, W/T/L {wtl(bs - db)}.", "",
     "| part | one-shot | depth box | boxsil | boxsil − box | kept (box / boxsil) |", "|---|---|---|---|---|---|"]
for p, r in zip(parts, a):
    L.append(f"| {p} | {r[0]:.3f} | {r[1]:.3f} | {r[2]:.3f} | {r[2] - r[1]:+.3f} | {D[p][3]:.0f} / {B[p][3]:.0f} |")
md = "\n".join(L) + "\n"
(HERE / "compare.md").write_text(md, encoding="utf-8")
sys.stdout.buffer.write(md.encode("utf-8"))
