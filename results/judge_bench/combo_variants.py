"""More variations of box + outline on the loops' real decisions (as combo_decisions.py; same 303 decisive
decisions, leave-one-part-out tuning, pooled accuracy). Every judge's change is in units of that judge's
spread over the part's programs (z) unless noted. Also scored on ALL pairs of the benchmark (summary.py
section 1, mean over parts) with the weights tuned on the decisions, as a check that a rule is not fit to the
decisions only.

    python results/judge_bench/combo_variants.py   -> combo_variants.md
"""
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import summary as sm  # noqa: E402

K = ["box", "sil_face", "sil_any", "relief", "chamfer"]
P = sm.load()
by = defaultdict(list)
for p in P.values():
    by[p["part"]].append(p)
SD, SDG = {}, {}
for k in K:
    allv = np.array([p[k] for p in P.values() if p.get(k) is not None])
    SDG[k] = allv.std() or 1.0
    for part, ps in by.items():
        v = np.array([p[k] for p in ps if p.get(k) is not None])
        SD[(part, k)] = (v.std() if len(v) > 1 else 0) or 1.0


def feats(a, b, part):
    """b vs a (b = the edit / the first of a pair)"""
    f = {"better": b["aln"] > a["aln"], "part": part, "base_box": a["box"]}
    for k in K:
        d = b[k] - a[k]
        f["d_" + k], f["z_" + k], f["g_" + k] = d, d / SD[(part, k)], d / SDG[k]
        rk = sorted(p[k] for p in by[part] if p.get(k) is not None)
        f["r_" + k] = (np.searchsorted(rk, b[k]) - np.searchsorted(rk, a[k])) / len(rk)
    return f


ok = lambda p: all(p.get(k) is not None for k in K)  # noqa: E731
D = []
for x in sm.decisions(P):
    if ok(x["base"]) and ok(x["cand"]):
        f = feats(x["base"], x["cand"], x["base"]["part"])
        f["kept_before"] = x["kept_before"]
        D.append(f)
PAIRS = [feats(b, a, part) for part, a, b in sm.pairs([p for p in P.values() if ok(p)])]

W = [0.05, 0.1, 0.15, 0.25, 0.35, 0.5, 0.75, 1.0, 1.5]
W2 = [0.0, 0.05, 0.1, 0.25, 0.5]
RULES = [
    ("box", [None], lambda x, a: x["d_box"] > 0),
    ("box + w outline (z, per part) [baseline]", W, lambda x, w: x["z_box"] + w * x["z_sil_face"] > 0),
    ("box + w outline (raw differences)", [0.1, 0.25, 0.5, 1, 2, 4], lambda x, w: x["d_box"] + w * x["d_sil_face"] > 0),
    ("box + w outline (z over all parts)", W, lambda x, w: x["g_box"] + w * x["g_sil_face"] > 0),
    ("box + w outline (rank within part)", W, lambda x, w: x["r_box"] + w * x["r_sil_face"] > 0),
    ("box + w outline-any-pose", W, lambda x, w: x["z_box"] + w * x["z_sil_any"] > 0),
    ("box + w (both outlines averaged)", W, lambda x, w: x["z_box"] + w * (x["z_sil_face"] + x["z_sil_any"]) / 2 > 0),
    ("box + 0.25 outline + v relief", W2, lambda x, v: x["z_box"] + 0.25 * x["z_sil_face"] + v * x["z_relief"] > 0),
    ("box + 0.25 outline + v chamfer", W2, lambda x, v: x["z_box"] + 0.25 * x["z_sil_face"] + v * x["z_chamfer"] > 0),
    ("box + 0.25 outline + v outline-any", W2, lambda x, v: x["z_box"] + 0.25 * x["z_sil_face"] + v * x["z_sil_any"] > 0),
    ("w by stage (0-1 kept / 2+ kept)", list(itertools.product(W, W)),
     lambda x, w: x["z_box"] + (w[0] if x["kept_before"] <= 1 else w[1]) * x["z_sil_face"] > 0),
    ("w by box level (kept program's box < / >= 0.85)", list(itertools.product(W, W)),
     lambda x, w: x["z_box"] + (w[0] if x["base_box"] < 0.85 else w[1]) * x["z_sil_face"] > 0),
    ("baseline, keep only if sum > t", [0.0, 0.05, 0.1, 0.2, 0.3, 0.5],
     lambda x, t: x["z_box"] + 0.25 * x["z_sil_face"] > t),
    ("baseline, keep if sum > -t (lenient)", [0.0, 0.05, 0.1, 0.2, 0.3],
     lambda x, t: x["z_box"] + 0.25 * x["z_sil_face"] > -t),
]


def acc(sel, f, a):
    return float(np.mean([f(x, a) == x["better"] for x in sel]))


def pair_acc(f, a):
    if "kept_before" not in PAIRS[0] and f.__code__.co_consts and "kept_before" in f.__code__.co_consts:
        return float("nan")             # pairs have no loop stage
    per = defaultdict(list)
    for x in PAIRS:
        per[x["part"]].append(f(x, a) == x["better"])
    return float(np.mean([np.mean(v) for v in per.values()]))


class LogisticRegression:
    """L2-penalised logistic regression (as sklearn's, C = 1), fitted with scipy"""
    def __init__(self, C=1.0):
        self.C = C

    def fit(self, X, y):
        from scipy.optimize import minimize
        X, y = np.asarray(X, float), np.asarray(y, float)

        def loss(th):
            z = X @ th[:-1] + th[-1]
            return np.sum(np.logaddexp(0, z) - y * z) + 0.5 / self.C * th[:-1] @ th[:-1]
        th = minimize(loss, np.zeros(X.shape[1] + 1), method="BFGS").x
        self.coef_, self.intercept_ = th[None, :-1], th[-1:]
        return self

    def predict(self, X):
        return (np.asarray(X, float) @ self.coef_[0] + self.intercept_[0]) > 0


def logistic_lopo(cols):
    hits = []
    for p in sorted({x["part"] for x in D}):
        tr = [x for x in D if x["part"] != p]
        te = [x for x in D if x["part"] == p]
        m = LogisticRegression(C=1.0).fit([[x[c] for c in cols] for x in tr], [x["better"] for x in tr])
        hits += list(m.predict([[x[c] for c in cols] for x in te]) == np.array([x["better"] for x in te]))
    m = LogisticRegression(C=1.0).fit([[x[c] for c in cols] for x in D], [x["better"] for x in D])
    return float(np.mean(hits)), dict(zip(cols, np.round(m.coef_[0], 2))), round(float(m.intercept_[0]), 2)


def main():
    parts = sorted({x["part"] for x in D})
    base_f = RULES[1][2]
    base_hits = None
    L = ["# Box + outline: more variations, on the loops' real decisions", "", __doc__.split("\n    python")[0].replace("\n", " "), "",
         f"{len(D)} decisive decisions with all five judges, {len(parts)} parts; {len(PAIRS)} decisive pairs for the check.", "",
         "| rule | decisions, held out | in-sample best | wins / losses vs baseline (same decisions) | all pairs, setting chosen on the decisions |",
         "|---|---|---|---|---|"]
    rows = []
    for name, grid, f in RULES:
        hits, chosen = [], []
        for p in parts:
            tr = [x for x in D if x["part"] != p]
            a = max(grid, key=lambda g: acc(tr, f, g))
            chosen.append(a)
            hits += [f(x, a) == x["better"] for x in D if x["part"] == p]
        best = max(grid, key=lambda g: acc(D, f, g))
        if base_hits is None and name.startswith("box + w outline (z, per part)"):
            base_hits = None
        rows.append((name, hits, best, acc(D, f, best), pair_acc(f, best)))
    base = next(h for n, h, *_ in rows if n.startswith("box + w outline (z, per part)"))
    for name, hits, best, ins, pa in rows:
        w = sum(1 for h, b in zip(hits, base) if h and not b)
        l = sum(1 for h, b in zip(hits, base) if b and not h)
        bs = "" if best is None else f" at {best if not isinstance(best, tuple) else '/'.join(map(str, best))}"
        L.append(f"| {name} | {np.mean(hits):.1%} | {ins:.1%}{bs} | {'-' if 'baseline]' in name else f'{w} / {l}'} | {'n/a' if pa != pa else f'{pa:.1%}'} |")
    L += ["", "## Logistic regression on the judges' changes (leave-one-part-out)", "",
          "| features | decisions, held out | weights on all decisions (intercept) |", "|---|---|---|"]
    for cols in (["z_box", "z_sil_face"], ["z_box", "z_sil_face", "z_sil_any", "z_relief", "z_chamfer"],
                 ["z_box", "z_sil_face", "d_box", "d_sil_face"]):
        h, coef, b = logistic_lopo(cols)
        L.append(f"| {', '.join(cols)} | {h:.1%} | {coef} ({b}) |")
    md = "\n".join(L) + "\n"
    (HERE / "combo_variants.md").write_text(md, encoding="utf-8")
    sys.stdout.buffer.write(md.encode("utf-8"))


if __name__ == "__main__":
    main()
