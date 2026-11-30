"""budget_guard.py: which configs it stops, and that it only matches their own processes."""
import subprocess
import time
from types import SimpleNamespace

import budget_guard


def _s(state="running", spent=0.0, done=0, per_part=0.0, crashed=0):
    return {"state": state, "spent": spent, "done": done, "per_part": per_part,
            "crashed": crashed}


def test_stop_rules():
    args = SimpleNamespace(cap=35.0, total_cap=None, max_per_part=1.2, min_parts=3)
    status = {"abl_premise_s1": _s(spent=36.0, done=20, per_part=0.9),       # over its cap
              "abl_self_refine_s1": _s(spent=5.0, done=4, per_part=1.25),    # too dear per part
              "abl_cheap": _s(spent=2.0, done=2, per_part=1.0),              # too few parts yet
              "abl_done": _s(state="finished", spent=99.0, done=36, per_part=2.75)}
    why = budget_guard.decide(status, args)
    assert set(why) == {"abl_premise_s1", "abl_self_refine_s1"}
    assert budget_guard.decide(status, args, stopped={"abl_premise_s1"}).keys() == \
        {"abl_self_refine_s1"}
    args.total_cap = 100.0                                                   # 142 > 100: all live
    assert set(budget_guard.decide(status, args)) == {"abl_premise_s1", "abl_self_refine_s1",
                                                       "abl_cheap"}


def test_stop_matches_only_its_own_config():
    def fake(name):     # a process whose command line looks like a refine.py lane
        return subprocess.Popen(["bash", "-c", f'exec -a "python refine.py t1 --name {name}" sleep 30'])
    procs = {n: fake(n) for n in ("abl_x", "abl_x_part2", "abl_x_s1")}
    try:
        time.sleep(0.3)
        budget_guard.stop("abl_x")
        time.sleep(0.3)
        alive = {n for n, p in procs.items() if p.poll() is None}
        assert alive == {"abl_x_s1"}
    finally:
        for p in procs.values():
            p.kill()


def test_crash_breaker():
    args = SimpleNamespace(cap=None, total_cap=None, max_per_part=None, min_parts=3,
                           max_crashed=3)
    status = {"rc_img": _s(spent=4.0, done=5, crashed=3), "rc_cam": _s(spent=4.0, done=5, crashed=2),
              "rc_old": _s(state="finished", crashed=5)}
    assert budget_guard.decide(status, args) == {"rc_img": "3 parts crashed (limit 3)"}
    args.max_crashed = None                                                  # off by default
    assert budget_guard.decide(status, args) == {}
