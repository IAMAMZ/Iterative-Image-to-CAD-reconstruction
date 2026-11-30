"""A starting program that fails to build is retried once before its part is skipped."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import layout  # noqa: E402
import refine  # noqa: E402


def _run(tmp_path, monkeypatch, outcomes):
    calls = []

    def fake_build(src, d, target, center, sandbox):
        calls.append(src)
        return outcomes[len(calls) - 1]

    monkeypatch.setattr(refine, "build", fake_build)
    monkeypatch.setattr(refine.time, "sleep", lambda s: None)
    init = tmp_path / "init"
    init.mkdir()
    (init / "part.py").write_text("result = None\n")
    args = argparse.Namespace(init=init, sandbox=False)
    part_out = tmp_path / "out"
    ok = refine.prepare_init(args, None, tmp_path / "part", part_out, None, None, None, None)
    meta = json.loads((part_out / "init" / layout.INTERNAL / "init.json").read_text())
    return ok, calls, meta


def test_transient_failure_is_retried(tmp_path, monkeypatch):
    ok, calls, meta = _run(tmp_path, monkeypatch, ["IndexError: list index out of range", None])
    assert ok and meta["ok"] and len(calls) == 2


def test_persistent_failure_skips_the_part(tmp_path, monkeypatch):
    ok, calls, meta = _run(tmp_path, monkeypatch, ["boom", "boom again"])
    assert not ok and not meta["ok"] and meta["error"] == "boom again" and len(calls) == 2


def test_renderer_failure_is_retried_not_sent_to_the_model(monkeypatch, tmp_path):
    """Exit code RENDER_EXIT (renderer failed, e.g. macOS display asleep) is retried after a
    wait; a real program error (exit 1) comes back at once for the model to repair."""
    import subprocess
    import generate_solid
    assert refine.RENDER_EXIT == generate_solid.RENDER_EXIT
    codes, waits = [refine.RENDER_EXIT, refine.RENDER_EXIT, 0], []
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        code = codes[len(calls) - 1]
        if code == 0:                 # a real successful build writes the solid and info.json
            (tmp_path / "c" / "solid.stl").write_text("")
            refine.layout.info(tmp_path / "c").parent.mkdir(parents=True, exist_ok=True)
            refine.layout.info(tmp_path / "c").write_text("{}")
        return subprocess.CompletedProcess(cmd, code, "", "[RENDER ] IndexError")

    monkeypatch.setattr(refine.subprocess, "run", fake_run)
    monkeypatch.setattr(refine.time, "sleep", waits.append)
    src = "import cadquery as cq\nresult = cq.Workplane().box(1, 1, 1)\n"
    assert refine.build(src, tmp_path / "c", tmp_path, (0, 0, 0)) is None
    assert len(calls) == 3 and waits == list(refine.RENDER_WAITS[:2])

    codes, calls[:] = [1], []
    monkeypatch.setattr(refine.subprocess, "run",
                        lambda cmd, **kw: (calls.append(cmd), subprocess.CompletedProcess(
                            cmd, 1, "", "[ERROR  ] ValueError: bad"))[1])
    assert "ValueError" in refine.build(src, tmp_path / "d", tmp_path, (0, 0, 0))
    assert len(calls) == 1


def test_renderer_exception_becomes_render_error(monkeypatch, tmp_path):
    import pytest
    import trimesh
    import generate_solid

    class Broken:
        def __init__(self, *a):
            raise IndexError("list index out of range")

    monkeypatch.setattr(generate_solid, "CQRenderer", Broken)
    rig = {"width": 64, "height": 64, "cameras": []}
    with pytest.raises(generate_solid.RenderError, match="IndexError"):
        generate_solid.render_mesh(trimesh.creation.box(), tmp_path, rig)
