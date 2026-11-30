"""The whole refinement loop end to end with the fake `echo` agent (no model needed)."""
import json
from pathlib import Path

import refine
from cadrille_init import to_refine_program
from summarize_runs import summarize

ROOT = Path(__file__).resolve().parents[1]


def test_refine_all_arms_with_echo(f360_target, tmp_path):
    init = tmp_path / "init"
    init.mkdir()
    name = f360_target.name
    (init / f"{name}.py").write_text(to_refine_program(
        (ROOT / "cadrille" / "work_dirs" / "f360_rl_test" / "py" / f"{name}.py").read_text()))
    out = tmp_path / "run"
    refine.main([str(f360_target), "--init", str(init), "--backend", "echo", "--arm", "all",
                 "--rounds", "2", "--budget-seconds", "600", "--out", str(out)])
    part = out / "parts" / name
    assert (part / "questions.json").exists()
    assert (part / "internal" / "view_weights.json").exists()
    for arm in refine.ARMS:
        rows = [json.loads(l) for l in (part / arm / "log.jsonl").read_text().splitlines()]
        assert rows[0]["round"] == 0 and rows[0]["iou3d"] is not None
        final = json.loads((part / arm / "result.json").read_text())
        assert final["stop"] in ("rounds", "no_change", "all_questions_yes", "budget")
        assert "best_geo" in final and "best_oracle" in final
        # `final` points at the state the arm ended with, which has its program and mesh
        assert (part / arm / "final").resolve() == Path(final["final_dir"]).resolve()
        assert (part / arm / "final" / "program.py").exists()
        for r in rows[1:]:
            assert (part / arm / r["dir"]).is_dir()          # round_NN_<outcome>
            assert r["dir"].endswith(("kept", "rejected", "failed", "no-change", "stopped"))
            if r["status"] == "ok":       # every built edit carries the shadow geo decision
                assert isinstance(r["geo_decision"], bool) and r["verdict"] is not None
                assert r["prompt_tokens"] > 0
                assert r["dir"].endswith("kept" if r["accepted"] else "rejected")
                assert (part / arm / r["dir"] / "renders" / "top_front.png").exists()
                assert (part / arm / r["dir"] / "diff" / "summary.png").exists()
    s = summarize(out)
    assert set(s) == set(refine.ARMS)
    for f in ("parts.csv", "edits.csv", "summary.json"):
        assert (out / "results" / f).exists()
    # pages for humans, written by report.py
    for f in ("README.md", "results.md", "config.json", "log.txt",
              f"parts/{name}/compare.png", f"parts/{name}/scores.md",
              f"parts/{name}/progress.png", "results/figures/progress_by_part.png"):
        assert (out / f).exists(), f
    assert name in (out / "results.md").read_text()
    assert "finished" in (out / "README.md").read_text()


def test_failed_starting_program_is_skipped(f360_target, tmp_path):
    init = tmp_path / "init"
    init.mkdir()
    (init / f"{f360_target.name}.py").write_text("import cadquery as cq\nresult = cq.Workplane()\n")
    out = tmp_path / "run"
    refine.main([str(f360_target), "--init", str(init), "--backend", "echo", "--arm", "geo",
                 "--rounds", "1", "--out", str(out)])
    part = out / "parts" / f360_target.name
    meta = json.loads((part / "init" / "internal" / "init.json").read_text())
    assert meta["ok"] is False and meta["error"]
    assert not (part / "geo").exists()
    assert (out / "README.md").exists()         # pages are written even when nothing ran


def test_default_run_folder_is_dated_and_named(f360_target, tmp_path, monkeypatch):
    init = tmp_path / "init"
    init.mkdir()
    (init / f"{f360_target.name}.py").write_text("import cadquery as cq\nresult = cq.Workplane()\n")
    monkeypatch.setattr(refine, "RUNS", tmp_path / "runs")
    refine.main([str(f360_target), "--init", str(init), "--backend", "echo", "--arm", "geo",
                 "--rounds", "1", "--name", "my test/run"])
    (run,) = (tmp_path / "runs").iterdir()
    assert run.name.endswith("_my-test-run") and run.name[:4].isdigit()


def test_all_yes_stop_rule():
    assert refine.stops_on_all_yes(refine.ARMS["vlm"], 0.5)           # CADCodeVerify: always
    assert not refine.stops_on_all_yes(refine.ARMS["hybrid"], 0.80)   # geometry disagrees
    assert refine.stops_on_all_yes(refine.ARMS["hybrid"], 0.99)       # both agree
    # 125152 (tuning): silhouette IoU 0.994 but wrong depth -> geo score 0.960, keep going
    assert not refine.stops_on_all_yes(refine.ARMS["hybrid"], 0.960)


# ---------------------------------------------------------------- ablation flags
def _echo_run(f360_target, tmp_path, *flags, rounds=2):
    init = tmp_path / "init"
    init.mkdir(parents=True)
    name = f360_target.name
    (init / f"{name}.py").write_text(to_refine_program(
        (ROOT / "cadrille" / "work_dirs" / "f360_rl_test" / "py" / f"{name}.py").read_text()))
    out = tmp_path / "run"
    refine.main([str(f360_target), "--init", str(init), "--backend", "echo", "--arm", "geo",
                 "--rounds", str(rounds), "--out", str(out), *flags])
    part = out / "parts" / name
    rows = [json.loads(l) for l in (part / "geo" / "log.jsonl").read_text().splitlines()]
    prompts = [json.loads((part / "geo" / r["dir"] / "conversation.json").read_text())["prompt"]
               for r in rows[1:] if r.get("dir")]
    return out, part, rows, prompts


def test_gate_off_keeps_every_built_edit(f360_target, tmp_path):
    out, _, rows, _ = _echo_run(f360_target, tmp_path, "--gate", "off", rounds=3)
    built = [r for r in rows[1:] if r["status"] == "ok"]
    assert built and all(r["accepted"] for r in built)
    assert all(isinstance(r["geo_decision"], bool) for r in built)   # shadow decision logged
    assert json.loads((out / "config.json").read_text())["gate"] == "off"


def test_one_view_uses_only_the_worst_view(f360_target, tmp_path):
    _, part, rows, prompts = _echo_run(f360_target, tmp_path, "--views", "worst")
    meta = json.loads((part / "internal" / "views.json").read_text())
    (view,) = meta["views"]
    assert rows[0]["views"] == [view]
    w, d, h = meta["bbox_size_one_view"]           # strict: this view's depth only
    for p in prompts:
        assert "one calibrated camera" in p and f'"{view}"' in p
        assert "this camera's depth map" in p and f"{w:.1f} x {d:.1f} x {h:.1f}" in p
        table = p.split("Per-view numbers")[1]
        assert sum(v in table for v in refine.GRID_VIEWS) == 1     # one row in the table


def test_one_view_rejects_judge_arms(f360_target, tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        refine.main([str(f360_target), "--backend", "echo", "--arm", "hybrid", "--views", "worst",
                     "--out", str(tmp_path / "run")])


def test_geo_signal_changes_evidence(f360_target, tmp_path):
    _, _, _, mask_prompts = _echo_run(f360_target, tmp_path / "m", "--geo-signal", "mask", rounds=1)
    _, _, rows, depth_prompts = _echo_run(f360_target, tmp_path / "d", "--geo-signal", "depth",
                                          rounds=1)
    m, d = mask_prompts[0], depth_prompts[0]
    assert "silhouette residual" in m and "depth error where" not in m and "depth MAE" not in m
    assert "depth error where" in d and "silhouette residual" not in d and "missing px" not in d
    assert "Image 3 is the depth error" in d                       # renumbered images


def test_signed_residual_view_sends_one_grid(f360_target, tmp_path):
    _, part, rows, prompts = _echo_run(f360_target, tmp_path, "--residual-view", "signed",
                                       rounds=1)
    p = prompts[0]
    assert "Image 3 is the outline AND the signed depth error" in p
    assert "silhouette residual" not in p and "depth error where" not in p
    assert "Image 4 zooms into the largest residual" in p and "signed depth error." in p
    d = part / "geo" / rows[1]["dir"] / "diff"
    assert all((d / f"{v}_depth_signed.png").exists() for v in refine.GRID_VIEWS)


def test_signed_residual_view_needs_depth(f360_target, tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        refine.main([str(f360_target), "--backend", "echo", "--arm", "geo", "--residual-view",
                     "signed", "--geo-signal", "mask", "--out", str(tmp_path / "run")])


def test_config_records_settings_and_new_flags_default_off(f360_target, tmp_path):
    out, *_ = _echo_run(f360_target, tmp_path, rounds=1)
    cfg = json.loads((out / "config.json").read_text())
    assert cfg["fix_placement"] is False and cfg["depth_gain_scale"] == 1.0
    s = cfg["settings"]
    assert s["gate_min_gain"] == 1e-3 and s["gate_max_view_drop"] == 0.05
    for k in ("BENEFIT", "TEMPERATURE", "BUILD_TIMEOUT", "DEPTH_CAP", "C_MIN", "DEPTH_TOL"):
        assert k in s


def test_fix_placement_and_depth_gain_scale_run(f360_target, tmp_path):
    """The opt-in fixes: the starting box (and so every build's centre) moves down, and the
    depth gate logs the scaled threshold."""
    import view_weights as vw
    from rig import load_rig
    out, part, rows, _ = _echo_run(f360_target, tmp_path, "--fix-placement", "--geo-signal",
                                   "depth", "--depth-gain-scale", "0.3", rounds=2)
    lo0, hi0 = vw.measure_bbox(f360_target, load_rig())
    lo1, hi1 = vw.measure_bbox(f360_target, load_rig(), v_offset=vw.FIXED_V_OFFSET)
    assert (lo1 + hi1)[2] < (lo0 + hi0)[2]                      # the box centre moves down
    built = [r for r in rows[1:] if r["status"] == "ok"]
    assert built
    for r in built:
        geo = json.loads((part / "geo" / r["dir"] / "conversation.json").read_text())["decision"]["geo"]
        assert geo["signal"] == "depth" and abs(geo["min_gain"] - 3e-4) < 1e-12
    assert json.loads((out / "config.json").read_text())["fix_placement"] is True


def test_open_solid_edit_counts_as_bad():
    """summarize_runs agrees with final_eval's rule (a): an edit that builds an open solid
    (no IoU) is harmful, not neutral; a failed build stays neutral (nothing was kept)."""
    from summarize_runs import outcome
    assert outcome({"status": "ok", "iou3d": None, "verdict": None}) == "bad"
    assert outcome({"status": "failed", "iou3d": None, "verdict": None}) == "neutral"
    assert outcome({"status": "ok", "iou3d": 0.5, "verdict": "neutral"}) == "neutral"
    assert outcome({"status": "ok", "iou3d": 0.9, "verdict": "beneficial"}) == "good"


def test_handover_to_judge_when_no_view_is_trusted(f360_target, tmp_path, monkeypatch):
    """--handover judge: with every view weight 0 the geo arm runs as premise (the judge
    decides, no geometric evidence); the folder keeps the geo name and logs why."""
    import vlm
    monkeypatch.setattr(vlm, "ECHO_NO_CHANGE_P", 0.0)
    monkeypatch.setattr(refine, "view_weights", lambda t, rig=None, **k: {
        c: 0.0 for c in ("top_front", "top_right", "top_back", "top_left")})
    out, part, rows, prompts = _echo_run(f360_target, tmp_path, "--handover", "judge", rounds=2)
    res = json.loads((part / "geo" / "result.json").read_text())
    assert res["decider"] == "premise"
    assert json.loads((part / "internal" / "handover.json").read_text())["runs_as"] == "premise"
    built = [r for r in rows[1:] if r["status"] == "ok"]
    assert built and all(r["vlm_decision"] is not None for r in built)      # the judge decided
    assert not any("silhouette" in p.lower() and "residual" in p.lower() for p in prompts)


def test_handover_keeps_the_gate_when_a_view_is_trusted(f360_target, tmp_path, monkeypatch):
    import vlm
    monkeypatch.setattr(vlm, "ECHO_NO_CHANGE_P", 0.0)
    out, part, rows, _ = _echo_run(f360_target, tmp_path, "--handover", "judge",
                                   "--weight-tol", "0.06", rounds=2)
    res = json.loads((part / "geo" / "result.json").read_text())
    assert res["decider"] == "geo" and not (part / "internal" / "handover.json").exists()
    built = [r for r in rows[1:] if r["status"] == "ok"]
    assert built and all(r["vlm_decision"] is None for r in built)          # the gate decided
    cfg = json.loads((out / "config.json").read_text())
    assert cfg["handover"] == "judge" and cfg["weight_tol"] == 0.06
