"""check_runs.rerun_command repeats the camera-free judge's flags (run_realcad.sh's default process)."""
import check_runs


def test_rerun_command_keeps_the_camfree_judge():
    cfg = {"arm": "main", "camfree": True, "judge": "boxsil", "box_tie": 0.02,
           "targets": {"p1": "data/generated/targets/realcad_test50/p1"}}
    cmd = check_runs.rerun_command(cfg, ["p1"], "rc_part2")
    for flag in ("--camfree", "--judge boxsil", "--box-tie 0.02"):
        assert flag in cmd


def test_rerun_command_leaves_out_the_defaults():
    cfg = {"arm": "main", "camfree": False, "judge": "sil", "box_tie": 0.01, "targets": {}}
    cmd = check_runs.rerun_command(cfg, ["p1"], "x")
    for flag in ("--camfree", "--judge", "--box-tie"):
        assert flag not in cmd
