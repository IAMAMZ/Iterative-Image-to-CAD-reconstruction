"""CADFather-style "output the best-scoring state" vs "output the last kept state", on the
configs where they differ (judge loops, no gate, hybrid). The best state is chosen by the
GT-free gate score (refine.py best_geo); both are then scored against the hidden GT.
Read-only. args: repo out_json"""
import glob
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(sys.argv[1])
sys.path.insert(0, str(REPO))
ARCH = REPO / "pdfs/iterative-cad-data_2026-11-29"


def find(p: str, run_dir: Path) -> Path:
    """An absolute path written on another machine -> the same path under this run folder."""
    q = Path(p)
    if q.exists():
        return q
    i = len(q.parts) - 1 - q.parts[::-1].index("parts")
    return run_dir.joinpath(*q.parts[i:])


def target(run_dir: Path, part: str) -> Path:
    t = Path(json.loads((run_dir / "config.json").read_text())["targets"][part])
    for root in (REPO, ARCH):
        c = t if t.is_absolute() else root / t
        if c.exists():
            return c
        c = root / "data/generated/targets" / t.parent.name / t.name
        if c.exists():
            return c
    raise FileNotFoundError(t)


def job(a):
    cfg, part, run_dir, final, best = a
    run_dir = Path(run_dir)
    tg = target(run_dir, part)
    out = {"config": cfg, "part": part}
    try:
        if "rc_" in cfg:                       # RealCAD: realcad_eval's aligned 3D IoU
            import realcad_eval as re_
            sd = str(re_.split_dir(tg))
            for k, d in (("final", final), ("best", best)):
                m = re_.score_candidate((str(tg), str(Path(d) / "solid.stl"), part, sd, "target"))
                out[k] = m.get("iou_aln")
        else:                                  # synthetic: eval3d (rule (a): open -> 0)
            import eval3d
            for k, d in (("final", final), ("best", best)):
                v = eval3d.evaluate(tg, Path(d)).get("iou3d")
                out[k] = 0.0 if v is None else v
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {e}"[:200]
    return out


jobs, seen = [], set()
for f in sorted(glob.glob(str(REPO / "runs/2026-11-2*_*/parts/*/*/result.json"))
                + sorted(glob.glob(str(ARCH / "runs/2026-11-2*_*/parts/*/*/result.json")))):
    f = Path(f)
    run_dir = f.parents[3]
    base = re.sub(r"_part\d+$", "", re.sub(r"^\d{4}-\d{2}-\d{2}_", "", run_dir.name))
    if base.startswith(("smoke", "rcpilot")):
        continue
    cfg = f"{base}/{f.parent.name}"
    part = f.parts[-3]
    if (cfg, part) in seen:                    # the archive repeats some local runs
        continue
    seen.add((cfg, part))
    r = json.loads(f.read_text())
    if "best_geo" not in r:
        continue
    final, best = find(r["final_dir"], run_dir), find(r["best_geo"]["dir"], run_dir)
    if final.name != best.name:
        jobs.append((cfg, part, str(run_dir), str(final), str(best)))

print(len(jobs), "parts where the best-scoring state is not the final one", flush=True)
with ProcessPoolExecutor(12) as ex:
    rows = list(ex.map(job, jobs))
json.dump(rows, open(sys.argv[2], "w"), indent=1)
import numpy as np  # noqa: E402
from collections import defaultdict  # noqa: E402
by = defaultdict(list)
for r in rows:
    if "error" in r or r.get("final") is None or r.get("best") is None:
        continue
    by[r["config"]].append(r["best"] - r["final"])
print("\nconfig | parts that differ | mean IoU change if we output the best-scoring state | better / tie / worse")
for c, d in sorted(by.items()):
    d = np.array(d)
    print(f"{c} | {len(d)} | {d.mean():+.3f} | {(d > 0.005).sum()} / {(abs(d) <= 0.005).sum()} / {(d < -0.005).sum()}")
print("errors:", sum("error" in r for r in rows), [r["error"] for r in rows if "error" in r][:3])
