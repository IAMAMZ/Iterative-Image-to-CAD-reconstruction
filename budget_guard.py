"""Stop runs that overspend while nobody is watching (e.g. overnight).

Every --every seconds it reads the run folders as check_runs.py does (the same cost
accounting: each arm's calls, the shared round-0 call and the question calls, at each run's
own prices) and stops a config's refine.py processes when
  - the config has spent more than --cap USD, or
  - after --min-parts finished parts, its mean $/part is above --max-per-part
    (the pilot rule "stop and re-plan above 1.5x the estimate", automated), or
  - --max-crashed of its parts have crashed (a systematic bug would otherwise spend a
    part's calls on every remaining part before anyone looks), or
  - all matched configs together have spent more than --total-cap USD (stops them all).
A stopped config's folders stay as they are; check_runs.py prints the rerun command.

    uv run python budget_guard.py --glob 'runs/*_abl_*' --parts data/fusion360/ablation.txt \\
        --cap 35 --max-per-part 1.2 \\
        --total-cap 50 > logs/budget_guard.log 2>&1 &

Never calls a model. Exits when every matched config has finished or been stopped.
"""
import argparse
import subprocess
import time
from pathlib import Path

import check_runs


def decide(status: dict, args, stopped=()) -> dict:
    """{config: why} for the configs to stop now, from check_runs.check's status."""
    out = {}
    live = {b: s for b, s in status.items() if b not in stopped and s["state"] != "finished"}
    if args.total_cap is not None and sum(s["spent"] for s in status.values()) > args.total_cap:
        total = sum(s["spent"] for s in status.values())
        return {b: f"all configs together spent ${total:.2f} > ${args.total_cap:.2f}" for b in live}
    for b, s in live.items():
        if args.cap is not None and s["spent"] > args.cap:
            out[b] = f"spent ${s['spent']:.2f} > cap ${args.cap:.2f}"
        elif (args.max_per_part is not None and s["done"] >= args.min_parts
              and s["per_part"] > args.max_per_part):
            out[b] = (f"${s['per_part']:.2f}/part over {s['done']} finished parts "
                      f"> ${args.max_per_part:.2f}")
        elif (getattr(args, "max_crashed", None) is not None
              and s.get("crashed", 0) >= args.max_crashed):
            out[b] = f"{s['crashed']} parts crashed (limit {args.max_crashed})"
    return out


def stop(base: str) -> None:
    """Kill the refine.py processes of one config (its _partN lanes included)."""
    subprocess.run(["pkill", "-f", f"refine\\.py.*--name {base}(_part[0-9]+)?( |$)"],
                   check=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--glob", required=True, help="run folders, as for check_runs.py")
    ap.add_argument("--parts", type=Path, required=True,
                    help="the runs' part list (e.g. data/realcad/test50_eval.txt). Required: a "
                         "wrong list matches no part and every config reads $0.00")
    ap.add_argument("--cap", type=float, default=None, help="USD per config")
    ap.add_argument("--total-cap", type=float, default=None, help="USD over all matched configs")
    ap.add_argument("--max-per-part", type=float, default=None, help="USD per finished part")
    ap.add_argument("--min-parts", type=int, default=3)
    ap.add_argument("--max-crashed", type=int, default=None, help="crashed parts per config")
    ap.add_argument("--every", type=float, default=300, help="seconds between checks")
    ap.add_argument("--hours", type=float, default=24, help="give up watching after this")
    ap.add_argument("--stale", type=float, default=15.0, help="as check_runs.py")
    args = ap.parse_args(argv)
    args.budget, args.retry_warn = float("inf"), 10**9        # check_runs.check needs them
    stopped, t_end = set(), time.time() + args.hours * 3600
    while time.time() < t_end:
        _, status = check_runs.check(args)
        for base, why in decide(status, args, stopped).items():
            stop(base)
            stopped.add(base)
            msg = f"{time.strftime('%a %H:%M')} stopped {base}: {why}"
            print(msg, flush=True)
            check_runs.notify([msg])
        spent = sum(s["spent"] for s in status.values())
        print(f"{time.strftime('%H:%M')} ${spent:.2f} spent; "
              + ", ".join(f"{b} {s['done']} done ${s['spent']:.2f}" for b, s in status.items()),
              flush=True)
        if status and all(s["state"] == "finished" or b in stopped for b, s in status.items()):
            print("every config finished or stopped", flush=True)
            return
        time.sleep(args.every)


if __name__ == "__main__":
    main()
