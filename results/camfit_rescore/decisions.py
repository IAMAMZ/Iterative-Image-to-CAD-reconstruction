"""Per-round keep/reject accuracy: at each round the VLM proposes an edit; a judge keeps it or not.
Right call = keep when the edit is truly better (3D IoU after alignment, `aln`) than the current program,
reject when it is truly worse. Edits within 0.02 of the current program count as ties (either call is fine),
reported apart.

The loop path is the one the run took (its own gate's calls set the current program). The other judges are
asked the same question on the same pairs: keep if score(edit) > score(current).
Compared programs as in refine.py: the edit after its mask fit if the fit was used, else the raw edit;
the current program = the last kept one (init after its mask fit at the start)."""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
TIE = 0.02
sc = {}
for f in (HERE / "candidates.csv", HERE / "gtfit" / "candidates.csv"):
    if f.exists():
        for r in csv.DictReader(open(f, encoding="utf-8")):
            sc[(r["run"], r["part"], r["cand"])] = r
if (HERE / "candidates_warm.csv").exists():
    for r in csv.DictReader(open(HERE / "candidates_warm.csv", encoding="utf-8")):
        if (r["run"], r["part"], r["cand"]) in sc:
            sc[(r["run"], r["part"], r["cand"])]["free_warm"] = r["free_warm"]

ARMS = {"gtfree_vggt": "VGGT cameras", "gtfree_pc": "picked cameras", "pair_vggt_signed": "GT-fit cameras"}
JUDGES = [("gate", "old judge (the loop's gate)"), ("free", "new judge: free, cold"), ("free_warm", "new judge: free, warm"),
          ("fixed", "silhouette through the cameras")]
runs = sorted({k[0] for k in sc})
stats = defaultdict(lambda: defaultdict(int))
rows = []
for run in runs:
    arm = run.rsplit("_part", 1)[0].split("_", 1)[1]
    for part in sorted({k[1] for k in sc if k[0] == run}):
        geo = ROOT / "runs" / run / "parts" / part / "geo"
        log = [json.loads(l) for l in (geo / "log.jsonl").read_text().splitlines()]
        r0 = next(r for r in log if r["round"] == 0)
        cur = "init_fit" if r0.get("mask_fit", {}).get("kept") and (run, part, "init_fit") in sc else "init"
        for r in log:
            k = r["round"]
            if k == 0 or r.get("status") != "ok":
                continue
            d = [x.name for x in geo.glob(f"round_{k:02d}_*")]
            if not d:
                continue
            cand = d[0] + ("/mask_fit" if r.get("mask_fit", {}).get("kept") else "")
            a, b = sc.get((run, part, cur)), sc.get((run, part, cand))
            if not (a and b and a.get("aln") and b.get("aln")):
                continue
            delta = float(b["aln"]) - float(a["aln"])
            truth = "tie" if abs(delta) <= TIE else "better" if delta > 0 else "worse"
            calls = {"gate": bool(r.get("accepted"))}
            for s in ("free", "free_warm", "fixed"):
                if a.get(s) and b.get(s):
                    calls[s] = float(b[s]) > float(a[s])
            for s, keep in calls.items():
                st = stats[(arm, s)]
                if truth == "tie":
                    st["tie"] += 1
                else:
                    st["n"] += 1
                    st["right"] += keep == (truth == "better")
                    st[f"{truth}_n"] += 1
                    st[f"{truth}_right"] += keep == (truth == "better")
            rows.append((ARMS.get(arm, arm), part, k, cur, cand, round(delta, 3), truth,
                         "keep" if calls["gate"] else "reject", "keep" if calls.get("free") else "reject"))
            if calls["gate"]:
                cur = cand

L = ["# Per-round decisions: does the judge keep the edits that truly help?", "", __doc__.split("\n\n")[0].replace("\n", " "), "",
     "| cameras | judge | right calls | truly better edits kept | truly worse edits rejected | ties |",
     "|---|---|---|---|---|---|"]
for arm in ARMS:
    for s, lab in JUDGES:
        st = stats.get((arm, s))
        if not st or not st["n"]:
            continue
        L.append(f"| {ARMS[arm]} | {lab} | **{st['right'] / st['n']:.0%}** ({st['right']}/{st['n']}) | "
                 f"{st['better_right']}/{st['better_n']} | {st['worse_right']}/{st['worse_n']} | {st['tie']} |")
L += ["", "Baselines: always reject = the share of truly worse edits; always keep = the share of truly better ones.", "",
      "| cameras | part | round | current | edit | true change | truth | old judge | new judge (cold) |",
      "|---|---|---|---|---|---|---|---|---|"]
L += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
md = "\n".join(L) + "\n"
(HERE / "decisions.md").write_text(md, encoding="utf-8")
print("\n".join(L[:16]))
