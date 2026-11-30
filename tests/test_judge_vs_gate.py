"""judge_vs_gate.py: per-edit decisions of the judge and the gate against the true label."""
import json

import numpy as np

import judge_vs_gate as jg
import refine


def _log(run, part, entries, arm="premise"):
    d = run / "parts" / part / arm
    d.mkdir(parents=True)
    (d / "log.jsonl").write_text("\n".join(json.dumps({"part": part, **e}) for e in entries))


def _edit(rnd, before, after, gate, judge, status="ok"):
    return {"round": rnd, "status": status, "iou3d_before": before, "iou3d": after,
            "verdict": refine.verdict_of(before, after), "geo_decision": gate,
            "vlm_decision": judge, "accepted": judge}


def test_edits_keep_only_labelled_built_edits_and_the_latest_rerun(tmp_path):
    a, b = tmp_path / "2026-11-29_abl_x", tmp_path / "2026-11-29_abl_x_part2"
    _log(a, "p1", [{"round": 0, "status": "ok", "iou3d": 0.5},
                   _edit(1, 0.5, 0.6, True, True),
                   {"round": 2, "status": "no_change", "verdict": None},
                   {"round": 3, "status": "ok", "verdict": None}])        # open solid: no label
    _log(a, "p2", [_edit(1, 0.5, 0.4, True, False)])                       # crashed, rerun below
    _log(b, "p2", [_edit(1, 0.5, 0.7, False, True), _edit(2, 0.7, 0.702, True, True)])
    rows = jg.edits([a, b])
    assert [(r["part"], r["round"], r["label"]) for r in rows] == [
        ("p1", 1, "beneficial"), ("p2", 1, "beneficial"), ("p2", 2, "neutral")]


def test_two_arms_in_one_run_stay_apart(tmp_path):
    run = tmp_path / "2026-11-29_rc_cam_part1"            # RealCAD: geo and premise per part
    _log(run, "p1", [_edit(1, 0.5, 0.6, True, None)], arm="geo")
    _log(run, "p1", [_edit(1, 0.5, 0.4, False, True)], arm="premise")
    rows = jg.edits([run])
    assert sorted((r["arm"], r["label"]) for r in rows) == [("geo", "beneficial"),
                                                            ("premise", "harmful")]
    out = tmp_path / "out"
    jg.main(["--glob", "*_rc_*", "--root", str(tmp_path), "--out", str(out)])
    md = (out / "README.md").read_text()
    assert "| rc_cam/geo | gate | 1 |" in md and "| rc_cam/premise | judge | 1 |" in md
    assert "| rc_cam/geo | judge |" not in md                # geo never asks the judge


def test_rates_and_paired_accuracy():
    mk = lambda part, label, gate, judge: {"part": part, "label": label, "gate": gate,
                                           "judge": judge}
    rows = [mk("p1", "beneficial", True, False), mk("p1", "harmful", False, True),
            mk("p2", "beneficial", True, True), mk("p2", "neutral", True, False),
            mk("p3", "harmful", False, False), mk("p3", "beneficial", False, None)]
    g, j = jg.rates(rows, "gate"), jg.rates(rows, "judge")
    assert (g["n"], g["decisive"], g["neutral"]) == (6, 5, 1)
    assert np.isclose(g["accuracy"], 4 / 5)               # misses only p3's beneficial edit
    assert np.isclose(g["harmful_kept"], 0) and np.isclose(g["beneficial_rejected"], 1 / 3)
    assert j["n"] == 5 and np.isclose(j["accuracy"], 2 / 4)
    assert np.isclose(j["harmful_kept"], 1 / 2) and np.isclose(j["beneficial_rejected"], 1 / 2)
    # paired: only the 4 decisive edits both ruled on; gate 4/4 right, judge 2/4
    assert np.isclose(jg.acc_diff(rows), 2 / 4 - 4 / 4)
    md = jg.report({"abl_x": rows}, "glob")
    assert "| abl_x | 5 | -50 pts" in md
    assert "| 2: 1 / 1 / 0 | 1: 0 / 0 / 1 |" in md        # gate-only keeps; judge-only keeps


def test_benefit_threshold_matches_the_loop():
    assert jg.BENEFIT == refine.BENEFIT == 0.005
