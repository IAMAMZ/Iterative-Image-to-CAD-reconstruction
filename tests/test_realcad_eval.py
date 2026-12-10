"""realcad_eval.py: the protocols are the published ones, the frame maps invert the target
builder's, the alignment undoes a known similarity, the GT scores ~perfect against itself, and
run folders are read as ok / invalid / missing the way refine.py writes them."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

import realcad_eval as re_

ROOT = Path(__file__).resolve().parents[1]
TGT = ROOT / "data" / "generated" / "targets"
MESH = Path(__file__).resolve().parent / "fixtures" / "00017363.stl"   # RealCAD test50 GT mesh
needs_targets = pytest.mark.skipif(
    not all((TGT / s / "00017363").exists() for s in ("realcad_test50", "realcad_test50_gt")),
    reason="build both target splits: data/realcad_targets.py (realcad_test50 and _gt)")


def test_protocol_helpers_match_cadrille():
    sys.path.insert(0, str(ROOT / "cadrille"))
    try:
        import eval_realcad
    except Exception as e:  # noqa: BLE001 - its imports may be missing on a slim install
        pytest.skip(f"cadrille/eval_realcad.py not importable: {e}")
    ours, theirs = re_.rotations24(), eval_realcad.rotations24()
    assert len(ours) == 24 and all(np.array_equal(a, b) for a, b in zip(ours, theirs))
    m = trimesh.load(MESH, force="mesh")
    assert np.allclose(re_.unit(m).vertices, eval_realcad.unit(m).vertices)


def test_chamfer_is_deepcads():
    """evaluate_ae_cd.chamfer_dist: mean squared NN distance both ways, summed."""
    rng = np.random.default_rng(0)
    a, b = rng.random((300, 3)), rng.random((200, 3)) + 0.1
    d1 = np.min(np.linalg.norm(a[:, None] - b[None], axis=2), 1)
    d2 = np.min(np.linalg.norm(b[:, None] - a[None], axis=2), 1)
    assert re_.chamfer_sq(a, b) == pytest.approx(np.mean(d1 ** 2) + np.mean(d2 ** 2))


def test_align_undoes_a_similarity():
    gt = trimesh.load(MESH, force="mesh")
    ang = np.radians([23.0, -41.0, 67.0])            # not an axis-aligned rotation
    R = trimesh.transformations.euler_matrix(*ang)[:3, :3]
    M = np.eye(4)
    M[:3, :3] = 1.7 * R
    M[:3, 3] = [0.3, -0.2, 0.5]
    moved = gt.copy()
    moved.apply_transform(M)
    A, info = re_.align(moved, gt)
    back = moved.copy()
    back.apply_transform(A)
    assert info["aln_scale"] == pytest.approx(1 / 1.7, rel=0.02)
    assert re_.iou(gt, back) > 0.97


def test_holm():
    assert re_.holm([0.01, 0.04, None]) == [0.02, 0.04, None]
    assert re_.holm([0.04, 0.01]) == [0.04, 0.02]


def test_qa_arms_match_refine():
    import refine
    assert re_.QA_ARMS == {a for a, s in refine.ARMS.items() if s["qa"]}


@needs_targets
@pytest.mark.parametrize("split", ["realcad_test50", "realcad_test50_gt"])
def test_to_cad_inverts_the_target_builder(split):
    """gt.stl (target frame) mapped back = the CAD mesh in data/realcad/<split>/meshes."""
    t = TGT / split / "00017363"
    g = trimesh.load(t / "gt.stl", force="mesh")
    cad = re_.gt_cad("00017363", re_.split_dir(t))
    v = re_.to_cad(t)(g.vertices)
    assert np.allclose(v, cad.vertices, atol=1e-6 * float(cad.extents.max()) + 1e-9)


@needs_targets
@pytest.mark.parametrize("split", ["realcad_test50", "realcad_test50_gt"])
def test_gt_scores_perfect_against_itself(tmp_path, split):
    t = TGT / split / "00017363"
    shutil.copy(t / "gt.stl", tmp_path / "solid.stl")
    out = re_.score_candidate((str(t), str(tmp_path / "solid.stl"), "00017363",
                               str(re_.split_dir(t)), "target"))
    assert "note" not in out, out.get("note")
    assert out["iou_reg"] > 0.99 and out["iou_aln"] > 0.98
    # cadrille's protocol searches only axis-aligned rotations: it recovers the oracle frame
    # (the CAD frame up to a quarter turn) but not the VGGT frame's turn about the table normal
    if split == "realcad_test50_gt":
        assert out["iou_cad"] > 0.98
    # the protocol's own noise floor: two independent 2000-point samples of one surface
    # (~6e-4 here; published methods score ~0.3 on real photos)
    assert out["orc_reg"] < 1.5e-3 and out["orc_aln"] < 1.5e-3


@needs_targets
def test_frame_free_scores_ignore_a_mirrored_registration(tmp_path):
    """00026341's VGGT cameras fit the GT-fit ones only mirrored (camera_similarity scale < 0).
    reg must then be left out, and aln / cad must not go through that registration: the GT,
    turned and scaled arbitrarily, still scores as the GT."""
    import trimesh
    t = TGT / "realcad_test50" / "00026341"
    g = re_.gt_cad("00026341", re_.split_dir(t))
    T = np.eye(4)
    a = np.radians(37.0)
    T[:3, :3] = 41.0 * np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    T[:3, 3] = [3.0, -2.0, 7.0]
    m = g.copy()
    m.apply_transform(T)
    m.export(tmp_path / "solid.stl")
    out = re_.score_candidate((str(t), str(tmp_path / "solid.stl"), "00026341",
                               str(re_.split_dir(t)), "target"))
    assert "degenerate camera registration" in (out.get("note") or ""), out
    assert out.get("iou_reg") is None and out.get("orc_reg") is None
    assert out["iou_aln"] > 0.95, out
    free = re_.score_candidate((None, str(tmp_path / "solid.stl"), "00026341",
                                str(re_.split_dir(t)), "free"))
    assert free["iou_aln"] == pytest.approx(out["iou_aln"]) and free["iou_cad"] == out["iou_cad"]


@needs_targets
def test_oracle_frame_has_the_table_under_the_part():
    """Every GT-fit target is turned so the table normal is +Z, as the prompts say, and uses
    the same photos as its image-only target."""
    import json
    for d in sorted((TGT / "realcad_test50_gt").iterdir()):
        info = json.loads((d / "internal" / "info.json").read_text())
        rig = json.loads((d / "internal" / "rig.json").read_text())
        assert all(np.asarray(c["pose_c2w"])[2, 3] > 0 for c in rig["cameras"]), d.name
        img = json.loads((TGT / "realcad_test50" / d.name / "internal" / "info.json").read_text())
        assert info["views"] == img["views"], d.name


def test_align_recovers_an_arbitrary_turn():
    """aln is frame-free: a part turned 40 deg about z (between the 24 axis-aligned starts,
    where ICP from those alone stuck) and scaled is put back on itself."""
    import trimesh
    g = trimesh.creation.box((3.0, 1.0, 0.4))
    g = g.union(trimesh.creation.box((0.6, 0.6, 1.2)).apply_translation((1.0, 0.0, 0.4)))
    m = g.copy()
    a = np.radians(40.0)
    T = np.eye(4)
    T[:3, :3] = 2.5 * np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    m.apply_transform(T)
    M, _ = re_.align(m, g)
    m.apply_transform(M)
    assert re_.iou(g, m) > 0.95


@needs_targets
def test_start_bbox_falls_back_and_skips():
    import refine
    from rig import load_rig_for
    img = TGT / "realcad_test50"
    cases = {"00017363": ("hull", None),          # consistent cameras and masks
             "00000797": ("depth", "hull is empty"),  # VGGT cameras contradict the masks
             "00103629": ("depth", "2+ views")}      # one usable photo: no hull
    for part, (want, why) in cases.items():
        lo, hi, src, notes = refine.start_bbox(img / part, load_rig_for(img / part), "masks")
        assert src == want, (part, notes)
        assert np.isfinite(lo).all() and np.isfinite(hi).all()
        assert (why is None and not notes) or any(why in n for n in notes), notes
    lo, hi, src, notes = refine.start_bbox(img / "00017363", load_rig_for(img / "00017363"), "depth")
    assert src == "depth" and not notes          # --bbox-from depth: unchanged behaviour


def _fake_run(tmp_path, arm="geo"):
    run = tmp_path / "2026-11-29_rc_img"
    (run / "parts").mkdir(parents=True)
    (run / "config.json").write_text(json.dumps({"arms": [arm], "prices": None, "targets": {}}))
    return run


def test_part_state_reads_refine_markers(tmp_path):
    run = _fake_run(tmp_path)
    pd = run / "parts" / "p1"
    assert re_.part_state(run, "p1", "geo", None)["status"] == "missing"
    (pd / "internal").mkdir(parents=True)
    (pd / "internal" / "skipped.json").write_text(json.dumps({"reason": "no usable starting box"}))
    st = re_.part_state(run, "p1", "geo", None)
    assert st["status"] == "invalid" and "starting box" in st["reason"]
    (pd / "internal" / "skipped.json").unlink()
    (pd / "init" / "internal").mkdir(parents=True)
    (pd / "init" / "internal" / "init.json").write_text(json.dumps({"ok": False}))
    assert re_.part_state(run, "p1", "geo", None)["status"] == "invalid"
    # a finished arm: round 0 is init_fit only if the round-0 mask fit was kept
    (pd / "init" / "internal" / "init.json").write_text(json.dumps({"ok": True, "transcript": []}))
    (pd / "geo").mkdir()
    (pd / "geo" / "result.json").write_text(json.dumps({"final_dir": str(pd / "geo" / "final")}))
    for kept, want in ((True, pd / "geo" / "init_fit"), (False, pd / "init")):
        (pd / "geo" / "log.jsonl").write_text(json.dumps({"round": 0, "mask_fit": {"kept": kept}}) + "\n")
        st = re_.part_state(run, "p1", "geo", None)
        assert st["status"] == "ok" and st["dirs"]["round0"] == want
    # refine.py stores final_dir as an absolute path: a run folder unpacked on another
    # machine still finds it under itself, nested (mask_fit) or outside the arm (init)
    for rel in ("geo/round_02_kept/mask_fit", "init"):
        (pd / "geo" / "result.json").write_text(json.dumps(
            {"final_dir": f"/elsewhere/runs/2026-11-29_x/parts/p1/{rel}"}))
        assert re_.part_state(run, "p1", "geo", None)["dirs"]["final"] == pd / rel


def test_stage_cost():
    st = {"cost_init": 0.05, "cost_arm": 0.30, "cost_questions": 0.10}
    assert re_.stage_cost(st, "init", False) == 0.05
    assert re_.stage_cost(st, "final", False) == pytest.approx(0.35)
    assert re_.stage_cost(st, "final", True) == pytest.approx(0.45)
    assert re_.stage_cost({"cost_init": None}, "final", True) is None


def test_questions_usage_cached_and_abstain_columns(tmp_path):
    prices = {"input_per_m": 1.0, "output_per_m": 2.0}
    run = _fake_run(tmp_path, arm="vlm")
    pd = run / "parts" / "00017363"
    (pd / "init" / "internal").mkdir(parents=True)
    (pd / "init" / "internal" / "init.json").write_text(json.dumps({
        "ok": True, "transcript": [{"prompt_tokens": 1000, "output_tokens": 500}]}))
    (pd / "internal").mkdir(parents=True)
    # simulate cached questions.json on rerun where usage.json delta is 0
    (pd / "internal" / "usage.json").write_text(json.dumps({
        "start": {"prompt_tokens": 0, "output_tokens": 0},
        "after_init": {"prompt_tokens": 1000, "output_tokens": 500},
        "after_questions": {"prompt_tokens": 1000, "output_tokens": 500}}))
    (pd / "questions.json").write_text(json.dumps({
        "questions": ["Is it flat?"],
        "usage": {"prompt_tokens": 2000, "output_tokens": 1000}}))
    (pd / "vlm").mkdir()
    (pd / "vlm" / "log.jsonl").write_text(json.dumps({"round": 0, "mask_fit": {"kept": True}}) + "\n")
    (pd / "vlm" / "result.json").write_text(json.dumps({
        "final_dir": str(pd / "vlm" / "final"), "prompt_tokens": 3000, "output_tokens": 1500}))
    st = re_.part_state(run, "00017363", "vlm", prices)
    assert st["cost_init"] == pytest.approx((1000 + 2 * 500) / 1e6)
    assert st["cost_questions"] == pytest.approx((2000 + 2 * 1000) / 1e6)
    assert re_.stage_cost(st, "final", True) == pytest.approx((6000 + 2 * 3000) / 1e6)

    # abstain table includes both round0 and init fallbacks
    import argparse
    args = argparse.Namespace(glob="runs/*_rc_*", parts=tmp_path / "parts.txt", out=tmp_path / "out")
    rows = [
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "init", "part": "p_ok",
         "status": "ok", "iou_aln": 0.30, "vggt_flag": "ok", "bbox_source": "hull", "gt95": True},
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "round0", "part": "p_ok",
         "status": "ok", "iou_aln": 0.40, "vggt_flag": "ok", "bbox_source": "hull", "gt95": True},
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "final", "part": "p_ok",
         "status": "ok", "iou_aln": 0.60, "vggt_flag": "ok", "bbox_source": "hull", "gt95": True},
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "init", "part": "p_bad",
         "status": "ok", "iou_aln": 0.50, "vggt_flag": "inconsistent_views", "bbox_source": "depth", "gt95": False},
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "round0", "part": "p_bad",
         "status": "ok", "iou_aln": 0.20, "vggt_flag": "inconsistent_views", "bbox_source": "depth", "gt95": False},
        {"config": "rc_img/geo", "setting": "realcad_test50", "stage": "final", "part": "p_bad",
         "status": "ok", "iou_aln": 0.10, "vggt_flag": "inconsistent_views", "bbox_source": "depth", "gt95": False},
    ]
    args.out.mkdir()
    re_.write_readme(args, rows, ["p_ok", "p_bad"], {})
    md = (args.out / "README.md").read_text()
    assert "abstain → round0" in md and "abstain → init" in md
    # final=(0.60+0.10)/2=0.350, abstain->round0=(0.60+0.20)/2=0.400, abstain->init=(0.60+0.50)/2=0.550
    assert "| rc_img/geo | v1 | 2 | 0.350 | 0.300 | 0.400 | 0.400 | 0.550 | 1 |" in md


def test_detail_strip_all_zero_weights_falls_back(tmp_path):
    from PIL import Image
    import refine
    for sub, box_w in (("t", 60), ("c", 30)):
        d = tmp_path / sub
        (d / "renders").mkdir(parents=True)
        (d / "internal").mkdir()
        (d / "diff").mkdir()
        m = np.zeros((128, 128), np.uint8)
        m[20:80, 20:20 + box_w] = 255
        Image.fromarray(m).save(d / "renders" / "v1_mask.png")
        Image.fromarray(np.zeros((128, 128, 3), np.uint8)).save(d / "renders" / "v1.png")
        if sub == "c":
            Image.fromarray(np.zeros((128, 128, 3), np.uint8)).save(d / "diff" / "v1_overlay.png")
        np.savez(d / "internal" / "depth.npz", v1=np.zeros((128, 128), np.float32))
        (d / "internal" / "info.json").write_text(json.dumps({
            "views": ["v1"], "mask_source": "png"}))
    png, v = refine.detail_strip(tmp_path / "t", tmp_path / "c", weights={"v1": 0.0})
    assert v == "v1" and png is not None


def test_check_runs_multilane_and_realcad_flags(tmp_path, monkeypatch):
    import argparse
    import os
    import time
    import check_runs
    monkeypatch.setattr(check_runs, "ROOT", tmp_path)
    parts_f = tmp_path / "parts.txt"
    parts_f.write_text("p1\np2\np3\np4\n")
    cfg = {"arm": "geo,vlm", "arms": ["geo", "vlm"], "rounds": 6, "weights": False,
           "mask_fit": True, "bbox_from": "masks", "gate_signal": "mask",
           "depth_align": "scale_shift", "prices": {"input_per_m": 1.0, "output_per_m": 2.0},
           "targets": {p: f"data/generated/targets/realcad_test50/{p}" for p in ("p1", "p2", "p3", "p4")}}
    cmd = check_runs.rerun_command(cfg, ["p4"], "rc_img_part3")
    for flag in ("--mask-fit", "--bbox-from masks", "--gate-signal mask",
                 "--depth-align scale_shift", "--no-weights", "--arm geo,vlm", "--rounds 6"):
        assert flag in cmd

    # Two active parallel lanes: lane 1 finished p1 and is working on p2; lane 2 crashed on p3
    # earlier and is now working on p4. Only p3 should count as crashed.
    now = time.time()
    r1 = tmp_path / "runs" / "2026-11-29_rc_img_part1"
    r2 = tmp_path / "runs" / "2026-11-29_rc_img_part2"
    for r in (r1, r2):
        (r / "parts").mkdir(parents=True)
        (r / "config.json").write_text(json.dumps(cfg))
        (r / "log.txt").write_text("started\n")
    # p1 done in r1 with shared init + questions usage
    p1 = r1 / "parts" / "p1"
    (p1 / "internal").mkdir(parents=True)
    (p1 / "internal" / "usage.json").write_text(json.dumps({
        "start": {"prompt_tokens": 0, "output_tokens": 0},
        "after_init": {"prompt_tokens": 1000, "output_tokens": 500},
        "after_questions": {"prompt_tokens": 2000, "output_tokens": 1000}}))
    for a in ("geo", "vlm"):
        (p1 / a).mkdir()
        (p1 / a / "result.json").write_text(json.dumps({"prompt_tokens": 500, "output_tokens": 250}))
    # p2 active in r1
    (r1 / "parts" / "p2" / "geo").mkdir(parents=True)
    (r1 / "parts" / "p2" / "geo" / "log.jsonl").write_text(json.dumps({"prompt_tokens": 100, "output_tokens": 50}) + "\n")
    # p3 older crash in r2, p4 active in r2
    p3 = r2 / "parts" / "p3" / "geo"
    p4 = r2 / "parts" / "p4" / "geo"
    p3.mkdir(parents=True)
    p4.mkdir(parents=True)
    (p3 / "log.jsonl").write_text("{}\n")
    os.utime(p3 / "log.jsonl", (now - 300, now - 300))
    (p4 / "log.jsonl").write_text("{}\n")
    os.utime(p4 / "log.jsonl", (now - 5, now - 5))

    args = argparse.Namespace(glob="runs/*_rc_*", parts=parts_f, budget=20.0, stale=15.0, retry_warn=10)
    lines, status = check_runs.check(args)
    assert status["rc_img"]["state"] == "running"
    assert status["rc_img"]["done"] == 1
    assert status["rc_img"]["missing"] == 1        # only p3 crashed; p2 and p4 are active
    assert "working on 2 parts" in "\n".join(lines)


# --repair (PLAN.md Deviation 7): meshes open only in how they were stored
def _export(wp, d):
    """A program's solid as generate_solid writes it: solid.step and solid.stl."""
    import cadquery as cq
    d.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(wp, str(d / "solid.step"))
    cq.exporters.export(wp, str(d / "solid.stl"))
    return trimesh.load(d / "solid.stl", force="mesh")


def _rounded_cube():                      # rc_cam 00014960's first program
    import cadquery as cq
    return cq.Workplane("XY").box(78, 78, 78).edges().fillet(2.0).rotate((0, 0, 0), (0, 0, 1), 45)


def _touching_rim():                      # rc_cam 00052829's judge final, before its mask fit
    import cadquery as cq
    pts = [(-100.0, 45.0), (-55.0, 0.0), (45.0, 0.0), (100.0, 20.0), (100.0, 45.0)]
    body = cq.Workplane("YZ", origin=(-17.5, 0, 0)).polyline(pts).close().extrude(35.0)
    # the pocket floor (z 42.5) meets the slanted back face exactly (y -97.5): zero thickness
    return body.cut(cq.Workplane("XY", origin=(0, 0, 42.5)).rect(30.0, 195.0).extrude(3.5))


@pytest.mark.parametrize("program,defect", [(_rounded_cube, "zero-area"),
                                            (_touching_rim, "own copy of an edge")],
                         ids=["zero-area triangles", "solid touching itself"])
def test_repair_closes_export_defects_without_moving_the_surface(tmp_path, program, defect):
    """CadQuery's export of these valid solids is not watertight, so rule (a) scores them 0;
    the repair makes them watertight with the same surface and volume."""
    wp = program()
    m = _export(wp, tmp_path)
    assert not m.is_watertight
    fixed, note = re_.repaired(m, tmp_path / "solid.step")
    assert fixed is not None and defect in note, note
    assert fixed.is_watertight and fixed.is_volume and re_.manifold_ok(fixed)
    assert np.isclose(fixed.area, m.area, rtol=1e-12) and np.isclose(fixed.volume, m.volume, rtol=1e-12)
    assert abs(fixed.volume / wp.val().Volume() - 1) < 1e-4


def test_repair_leaves_a_real_hole_open(tmp_path):
    import cadquery as cq
    _export(cq.Workplane("XY").box(2, 3, 4), tmp_path)
    m = trimesh.creation.box((2.0, 3.0, 4.0))
    holed = trimesh.Trimesh(m.vertices, m.faces[1:], process=False)   # one triangle missing
    fixed, why = re_.repaired(holed, tmp_path / "solid.step")
    assert fixed is None and "open, not only in storage" in why       # 0.75 x the volume
    assert re_.repair_mesh(holed)[0] is None                          # no pairing closes it
    assert re_.repaired(holed, None)[0] is None                       # no CAD solid: keeps 0


@needs_targets
@needs_targets
def test_score_candidate_repairs_only_with_the_flag(tmp_path):
    t = TGT / "realcad_test50_gt" / "00017363"
    _export(_rounded_cube(), tmp_path)
    job = (str(t), str(tmp_path / "solid.stl"), "00017363", str(re_.split_dir(t)), "target")
    pre = re_.score_candidate(job)                                    # rule (a): open -> 0
    assert "note" not in pre, pre.get("note")
    assert pre["watertight"] is False and pre["iou_aln"] == 0.0 and pre["iou_reg"] == 0.0
    assert "repaired" not in pre
    rep = re_.score_candidate(job + (True,))
    assert rep["watertight"] is False and rep["repaired"] and "zero-area" in rep["repair"]
    assert rep["iou_aln"] > 0 and rep["iou_cad"] > 0
    assert rep["orc_aln"] == pytest.approx(pre["orc_aln"], rel=0.05)  # same surface
