"""Stopping by the number of edits done (as by_round.py, same runs and parts):
1. by edits kept so far, and by rounds since the last kept edit (rejections in a row): chance the next edit is
   good, and the realised gain;
2. stopping rules replayed on the real trajectories (stopping only cuts a run short, so this is exact):
   final mean aln, edits (Gemini calls) used, and share of the full 6-round gain kept.

    python results/stopping/rules.py   -> rules.md
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import by_round as br  # noqa: E402

T = br.trajectories()
for t in T:
    since = 0
    for s in t["steps"]:
        s["since"] = since
        since = 0 if s["accepted"] else since + 1


def replay(t, max_rounds=6, max_kept=99, patience=99):
    cur, kept, rej, used = t["init"], 0, 0, 0
    for s in t["steps"]:
        if s["round"] > max_rounds or kept >= max_kept or rej >= patience:
            break
        used += 1
        if s["accepted"]:
            cur, kept, rej = s["new"], kept + 1, 0
        else:
            rej += 1
    return cur, used


def main():
    L = ["# Stopping by the number of edits done", "", br.__doc__.split("\n    python")[0].replace("\n", " "), "",
         rules_doc := __doc__.split("\n    python")[0].replace("\n", " "), ""]
    for judge in ("depth box", "boxsil", "both"):
        TT = [t for t in T if judge == "both" or t["judge"] == judge]
        S = [s for t in TT for s in t["steps"]]
        L += [f"## {judge} ({len(TT)} parts)", "", "### By edits kept so far", ""] + [h.format(k="kept so far") for h in br.HDR]
        for k in range(4):
            L.append(br.row(str(k), [s for s in S if s["kept_before"] == k]))
        L.append(br.row("4+", [s for s in S if s["kept_before"] >= 4]))
        L += ["", "### By rejections in a row (rounds since the last kept edit)", ""] + [h.format(k="rejections in a row") for h in br.HDR]
        for k in range(4):
            L.append(br.row(str(k), [s for s in S if s["since"] == k]))
        L.append(br.row("4+", [s for s in S if s["since"] >= 4]))
        init = np.mean([t["init"] for t in TT])
        full = np.mean([replay(t)[0] for t in TT])
        L += ["", "### Stopping rules", "", f"One-shot {init:.3f}; full 6 rounds {full:.3f} (+{full - init:.3f}).", "",
              "| rule | final mean aln | gain vs one-shot | share of full gain | edits used per part | share of edits |",
              "|---|---|---|---|---|---|"]
        n_full = np.mean([replay(t)[1] for t in TT])
        rules = [(f"stop after round {r}", dict(max_rounds=r)) for r in (1, 2, 3, 4, 5, 6)]
        rules += [(f"stop after {k} kept edits", dict(max_kept=k)) for k in (1, 2, 3)]
        rules += [(f"stop after {p} rejections in a row", dict(patience=p)) for p in (1, 2, 3)]
        rules += [("stop after 2 kept or 2 rejections in a row", dict(max_kept=2, patience=2)),
                  ("stop after 3 kept or 3 rejections in a row", dict(max_kept=3, patience=3))]
        for lab, kw in rules:
            res = [replay(t, **kw) for t in TT]
            f, u = np.mean([r[0] for r in res]), np.mean([r[1] for r in res])
            L.append(f"| {lab} | {f:.3f} | {f - init:+.3f} | {(f - init) / (full - init):.0%} | {u:.1f} | {u / n_full:.0%} |")
        L.append("")
    md = "\n".join(L) + "\n"
    (HERE / "rules.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
