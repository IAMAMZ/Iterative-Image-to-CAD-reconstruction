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
MESH = ROOT / "data" / "realcad" / "test50" / "meshes" / "00017363.stl"   # tracked in git
needs_targets = pytest.mark.skipif(not (TGT / "realcad_test50" / "00017363").exists(),
                                   reason="build the targets: data/realcad_targets.py")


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
    assert out["iou_reg"] > 0.99 and out["iou_aln"] > 0.98 and out["iou_cad"] > 0.98
    # the protocol's own noise floor: two independent 2000-point samples of one surface
    # (~6e-4 here; published methods score ~0.3 on real photos)
    assert out["orc_reg"] < 1.5e-3 and out["orc_aln"] < 1.5e-3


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


def test_stage_cost():
    st = {"cost_init": 0.05, "cost_arm": 0.30, "cost_questions": 0.10}
    assert re_.stage_cost(st, "init", False) == 0.05
    assert re_.stage_cost(st, "final", False) == pytest.approx(0.35)
    assert re_.stage_cost(st, "final", True) == pytest.approx(0.45)
    assert re_.stage_cost({"cost_init": None}, "final", True) is None
