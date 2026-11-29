"""Who judges edits better, on the same edits: the VLM judge or the geometric gate (A2).

    uv run python judge_vs_gate.py                                   # every runs/*_abl_* folder
    uv run python judge_vs_gate.py --glob 'runs/*_abl_premise_s1*' --out runs/judge_vs_gate
    uv run python judge_vs_gate.py --glob 'runs/*_rc_*' --parts data/realcad/test50_eval.txt \
        --out runs/judge_vs_gate_rc                                  # RealCAD, per setting and arm

Every built edit of a loop is logged with
  * the gate's decision (`geo_decision`, computed for every arm, even when it does not decide),
  * the judge's decision (`vlm_decision`, when the judge was asked: `premise` and `vlm` always,
    `hybrid` only when the gate kept the edit or was inconclusive, any arm with --shadow-judge),
  * the true label from the hidden GT: the 3D IoU change against the program it would replace,
    beneficial / harmful / neutral at +-refine.BENEFIT (0.005). Never seen by the loop.
Per config and decider: accuracy on the decisive edits (keep a beneficial edit, reject a harmful
one; neutral edits are either way), the harmful-kept rate and the beneficial-rejected rate, with
95 % CIs from a bootstrap over parts (edits of one part are not independent). Where both
deciders ruled on the same edits: the paired difference in accuracy (judge - gate, same
bootstrap) and the edits they disagree on, by true label.

A run with several arms in one call (the RealCAD runs: geo and premise per part) gives one
config per arm, `<config>/<arm>`. In RealCAD's image-only setting (`rc_img`) the loop's 3D IoU
is taken in VGGT's frame, which can be far off, so most of its labels are neutral and say
little; the oracle setting's (`rc_cam`) labels are exact.

Writes <out>/judge_vs_gate.csv (one row per edit) and <out>/README.md. Reads files only.
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

import final_eval
from refine import BENEFIT

ROOT = Path(__file__).resolve().parent
DECIDERS = {"gate": "geo_decision", "judge": "vlm_decision"}
LABELS = ("beneficial", "neutral", "harmful")


def edits(run_dirs, parts=None):
    """One dict per evaluated edit (built, checked, true label known) of one config."""
    logs = {}                       # a part rerun in a later _partN folder replaces the earlier
    for rd in run_dirs:             # one, as in final_eval (run_dirs are sorted by name); keyed
        for log in sorted(rd.glob("parts/*/*/log.jsonl")):    # by (part, arm), as a RealCAD
            logs[(log.parts[-3], log.parts[-2])] = (rd, log)  # run has two arms per part
    out = []
    for (part, arm), (rd, log) in sorted(logs.items()):
        if parts is not None and part not in parts:
            continue
        for line in log.read_text().splitlines():
            e = json.loads(line)
            if e.get("round", 0) < 1 or e.get("status") != "ok" or e.get("verdict") is None:
                continue
            out.append({"run": rd.name, "part": part, "arm": arm, "round": e["round"],
                        "label": e["verdict"], "accepted": e.get("accepted"),
                        "gate": e.get("geo_decision"), "judge": e.get("vlm_decision"),
                        "gate_inconclusive": e.get("geo_inconclusive"),
                        "d_iou3d": e["iou3d"] - e["iou3d_before"],
                        "change_tag": e.get("change_tag")})
    return out


def rates(rows, who):
    """Counts and rates of one decider over the edits it ruled on."""
    rs = [r for r in rows if r[who] is not None]
    keep = lambda r: bool(r[who])
    ben = [r for r in rs if r["label"] == "beneficial"]
    harm = [r for r in rs if r["label"] == "harmful"]
    dec = ben + harm
    ok = sum(keep(r) for r in ben) + sum(not keep(r) for r in harm)
    return {"n": len(rs), "decisive": len(dec), "beneficial": len(ben), "harmful": len(harm),
            "neutral": len(rs) - len(dec), "keep_rate": np.mean([keep(r) for r in rs]) if rs else np.nan,
            "accuracy": ok / len(dec) if dec else np.nan,
            "harmful_kept": np.mean([keep(r) for r in harm]) if harm else np.nan,
            "beneficial_rejected": np.mean([not keep(r) for r in ben]) if ben else np.nan}


def by_part(rows):
    g = defaultdict(list)
    for r in rows:
        g[r["part"]].append(r)
    return g


def cluster_ci(rows, stat, n=5000, seed=0):
    """95 % CI of stat(rows) from a bootstrap over parts."""
    g = by_part(rows)
    keys = sorted(g)
    if len(keys) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(keys), len(keys))
        v = stat([r for i in pick for r in g[keys[i]]])
        if np.isfinite(v):
            vals.append(v)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (np.nan, np.nan)


def paired_rows(rows):
    return [r for r in rows if r["gate"] is not None and r["judge"] is not None]


def acc_diff(rows):
    """judge accuracy - gate accuracy on the decisive edits both ruled on."""
    rows = [r for r in paired_rows(rows) if r["label"] != "neutral"]
    if not rows:
        return np.nan
    right = lambda r, who: bool(r[who]) == (r["label"] == "beneficial")
    return float(np.mean([right(r, "judge") for r in rows]) - np.mean([right(r, "gate") for r in rows]))


def pct(x):
    return "–" if x is None or not np.isfinite(x) else f"{100 * x:.0f} %"


def ci_txt(ci):
    return "" if not all(np.isfinite(ci)) else f" [{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]"


def report(all_rows, glob):
    L = [f"# Judge vs gate on the same edits ({glob})", "",
         "Each built edit's true label is its 3D IoU change against the program it would replace "
         f"(beneficial > +{BENEFIT}, harmful < −{BENEFIT}, else neutral), from the hidden GT, never "
         "seen by the loop. **Accuracy** is on the decisive (non-neutral) edits: keep a beneficial "
         "one, reject a harmful one. CIs: 95 %, bootstrap over parts.", "",
         "| config | decider | edits ruled | beneficial / neutral / harmful | keeps | accuracy "
         "[95% CI] | harmful kept [CI] | beneficial rejected [CI] |",
         "|---|---|---|---|---|---|---|---|"]
    for cfg in sorted(all_rows):
        rows = all_rows[cfg]
        for who in DECIDERS:
            s = rates(rows, who)
            if not s["n"]:
                continue
            sub = [r for r in rows if r[who] is not None]
            a = cluster_ci(sub, lambda rs: rates(rs, who)["accuracy"])
            h = cluster_ci(sub, lambda rs: rates(rs, who)["harmful_kept"])
            b = cluster_ci(sub, lambda rs: rates(rs, who)["beneficial_rejected"])
            L.append(f"| {cfg} | {who} | {s['n']} | {s['beneficial']} / {s['neutral']} / "
                     f"{s['harmful']} | {pct(s['keep_rate'])} | {pct(s['accuracy'])}{ci_txt(a)} | "
                     f"{pct(s['harmful_kept'])}{ci_txt(h)} | {pct(s['beneficial_rejected'])}{ci_txt(b)} |")
    L += ["", "## Both deciders on the same edits", "",
          "Δ accuracy = judge − gate on the decisive edits both ruled on (bootstrap over parts). "
          "The disagreements are where the choice of decider matters; each cell is "
          "beneficial / neutral / harmful by the true label.", "",
          "| config | edits both ruled | Δ accuracy (judge − gate) [95% CI] | gate keeps, judge "
          "rejects | gate rejects, judge keeps |", "|---|---|---|---|---|"]
    for cfg in sorted(all_rows):
        pr = paired_rows(all_rows[cfg])
        if not pr:
            continue
        d, ci = acc_diff(pr), cluster_ci(pr, acc_diff)
        cnt = lambda rs: " / ".join(str(sum(r["label"] == l for r in rs)) for l in LABELS)
        gk = [r for r in pr if r["gate"] and not r["judge"]]
        jk = [r for r in pr if r["judge"] and not r["gate"]]
        dtxt = "–" if not np.isfinite(d) else f"{100 * d:+.0f} pts"
        if all(np.isfinite(ci)):
            dtxt += f" [{100 * ci[0]:+.0f}, {100 * ci[1]:+.0f}]"
        L.append(f"| {cfg} | {len(pr)} | {dtxt} | {len(gk)}: {cnt(gk)} | {len(jk)}: {cnt(jk)} |")
    L += ["", "Notes: the gate's decision is logged for every arm, so `gate` rows of arms it does "
          "not steer (`premise`, `--gate off`) are its shadow decisions on that arm's own edits. "
          "Different configs make different edits, so compare deciders within a config, not "
          "across rows. In `hybrid` the judge is asked only when the gate keeps an edit or is "
          "inconclusive, so its `judge` row there covers that selected subset. Edits whose 3D "
          "IoU cannot be computed (open solids) have no label and are left out. RealCAD "
          "image-only (`rc_img`) labels are 3D IoU in VGGT's frame, often far off, so most of "
          "its edits are neutral; read the `rc_cam` rows."]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--glob", default="runs/*_abl_*")
    ap.add_argument("--parts", type=Path, default=None, help="only these parts (default: all)")
    ap.add_argument("--out", type=Path, default=ROOT / "runs/judge_vs_gate")
    ap.add_argument("--root", type=Path, default=ROOT, help="--glob is relative to this")
    args = ap.parse_args(argv)
    parts = None if args.parts is None else {
        l.strip() for l in args.parts.read_text().splitlines() if l.strip()}
    cfgs = defaultdict(list)                   # {config: run folders}, _partN merged
    for d in sorted(args.root.glob(args.glob)):
        m = final_eval.PART_RE.match(d.name)
        if d.is_dir() and m:
            cfgs[m["base"]].append(d)
    if not cfgs:
        raise SystemExit(f"no run folders match {args.glob}")
    all_rows = {}
    for c, d in cfgs.items():              # several arms in one run: one config per arm
        rows = edits(d, parts)
        arms = sorted({r["arm"] for r in rows})
        for a in arms:
            all_rows[c if len(arms) == 1 else f"{c}/{a}"] = [r for r in rows if r["arm"] == a]
    args.out.mkdir(parents=True, exist_ok=True)
    cols = ["config", "run", "part", "arm", "round", "label", "d_iou3d", "accepted", "gate",
            "gate_inconclusive", "judge", "change_tag"]
    with open(args.out / "judge_vs_gate.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        for c in sorted(all_rows):
            w.writerows({"config": c, **r} for r in all_rows[c])
    md = report(all_rows, args.glob)
    (args.out / "README.md").write_text(md)
    print(md)
    print(f"wrote {args.out / 'judge_vs_gate.csv'} and README.md")


if __name__ == "__main__":
    main()
