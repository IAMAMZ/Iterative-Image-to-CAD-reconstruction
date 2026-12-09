"""Does adding the outline (sil_face / sil_any) or relief score to the depth box help? Leave-one-part-out.

The 8 parts with loop runs (all their programs, as in README "By kind of part"). Each judge's score is
standardised within its part (z-score over that part's programs; uses no ground truth), then
    combo = z(depthbox) + w1 * z(other1) [+ w2 * z(other2)]
For each held-out part the weights are chosen on the other 7 (best mean pair accuracy; ties -> smaller
weights), then the held-out part is scored with them. The held-out accuracies are averaged.

    python results/judge_bench/combine.py      # -> results/judge_bench/combine.md
"""
import csv
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "data"))
from judge_bench import JUDGES, pair_acc, zpart  # noqa: E402

W = [0, 0.1, 0.25, 0.5, 1.0, 2.0]


def load():
    rows = [r for r in csv.DictReader(open(HERE / "programs.csv", encoding="utf-8")) if not r.get("note")]
    for r in rows:
        r["aln"] = float(r["aln"])
        for k in JUDGES:
            r[k] = float(r[k]) if r.get(k) not in (None, "") else None
    loop = {r["part"] for r in rows if r["source"].startswith("loop")}
    rows = [r for r in rows if r["part"] in loop and all(r[k] is not None for k in JUDGES)]
    z = {k: zpart(rows, k) for k in JUDGES}
    for r in rows:
        for k in JUDGES:
            r["z_" + k] = z[k][id(r)]
    return rows, sorted(loop)


def combo(rows, others, ws, key="c"):
    for r in rows:
        r[key] = r["z_depthbox"] + sum(w * r["z_" + o] for o, w in zip(others, ws))


def acc_by_part(rows, key, parts):
    return {p: pair_acc([r for r in rows if r["part"] == p], key)[0] for p in parts}


def main():
    rows, parts = load()
    L = ["# Depth box + other judges: leave-one-part-out", "", __doc__.split("\n\n")[1].replace("\n", " "), "",
         f"{len(rows)} programs, {len(parts)} parts. Weight grid: {W}.", ""]
    singles = {k: acc_by_part(rows, k, parts) for k in JUDGES}
    setups = [("sil_face",), ("sil_any",), ("relief",), ("sil_face", "relief"), ("sil_any", "relief")]
    res = {}
    for others in setups:
        held, chosen = {}, {}
        grid = list(itertools.product(W, repeat=len(others)))
        for p in parts:
            train = [q for q in parts if q != p]
            best = None
            for ws in grid:
                combo(rows, others, ws)
                a = np.mean(list(acc_by_part(rows, "c", train).values()))
                if best is None or a > best[0] + 1e-9:
                    best = (a, ws)
            combo(rows, others, best[1])
            held[p] = acc_by_part(rows, "c", [p])[p]
            chosen[p] = best[1]
        # also: the in-sample best fixed weight (optimistic, for reference)
        fixed = max(grid, key=lambda ws: (combo(rows, others, ws), np.mean(list(acc_by_part(rows, "c", parts).values())))[1])
        combo(rows, others, fixed)
        res[others] = (held, chosen, fixed, np.mean(list(acc_by_part(rows, "c", parts).values())))
    head = ["depthbox"] + [" + ".join(o) for o in setups]
    L += ["## Held-out accuracy per part (share of decisive pairs ordered right)", "",
          "| part | " + " | ".join(["sil_any", "sil_face", "relief"] + [h if i == 0 else f"depthbox + {h}" for i, h in enumerate(head)]) + " |",
          "|---" * (5 + len(setups)) + "|"]
    for p in parts:
        cells = [singles[k][p] for k in ("sil_any", "sil_face", "relief", "depthbox")] + [res[o][0][p] for o in setups]
        L.append(f"| {p} | " + " | ".join(f"{c:.0%}" for c in cells) + " |")
    means = [np.mean(list(singles[k].values())) for k in ("sil_any", "sil_face", "relief", "depthbox")] + \
            [np.mean(list(res[o][0].values())) for o in setups]
    L.append("| **mean** | " + " | ".join(f"**{m:.1%}**" for m in means) + " |")
    L += ["", "## Weights chosen on the other 7 parts (per held-out part)", "",
          "| combination | " + " | ".join(parts) + " | best fixed weight on all 8 (in-sample) |",
          "|---" * (len(parts) + 2) + "|"]
    for o in setups:
        held, chosen, fixed, fa = res[o]
        L.append(f"| depthbox + {' + '.join(o)} | " + " | ".join("/".join(f"{w:g}" for w in chosen[p]) for p in parts)
                 + f" | {'/'.join(f'{w:g}' for w in fixed)} -> {fa:.1%} |")
    md = "\n".join(L) + "\n"
    (HERE / "combine.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
