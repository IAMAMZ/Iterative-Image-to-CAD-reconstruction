"""--mask-fit: the silhouette fit finds a known scale and move, and the program block it
writes builds, merges with an earlier one and disappears when the factors return to 1."""
import json

import numpy as np
import pytest

import mask_fit
from generate_solid import generate
from rig import load_rig

BOX = "import cadquery as cq\nresult = cq.Workplane().box({}, 20, 10).translate(({}, 0, 0))\n"


def test_block_merges_and_removes():
    src = BOX.format(40, 0)
    a = mask_fit.apply_scale(src, (0.5, 1.0, 2.0), "first")
    assert mask_fit.current_scale(a) == (0.5, 1.0, 2.0)
    b = mask_fit.apply_scale(a, (2.0, 1.0, 1.0), "second")       # factors multiply
    assert b.count(mask_fit.BEGIN) == 1 and mask_fit.current_scale(b) == (1.0, 1.0, 2.0)
    c = mask_fit.apply_scale(b, (1.0, 1.0, 0.5), "third")        # back to 1: block removed
    assert mask_fit.BEGIN not in c and c.strip() == src.strip()


@pytest.fixture(scope="module")
def boxes(tmp_path_factory):
    """Target: a 40 x 20 x 10 box. Candidate: 30 long and 6 units off along X."""
    tmp, rig = tmp_path_factory.mktemp("fit"), load_rig()
    (tmp / "target.py").write_text(BOX.format(40, 0))
    (tmp / "cand.py").write_text(BOX.format(30, 6))
    generate(tmp / "target.py", tmp / "target", rig)
    norm = json.loads((tmp / "target" / "internal" / "info.json").read_text())["normalization"]
    generate(tmp / "cand.py", tmp / "cand", rig, norm)
    return tmp, rig, norm


def test_fit_recovers_scale_and_move(boxes):
    tmp, rig, norm = boxes
    f = mask_fit.fit(tmp / "target", tmp / "cand")
    assert f["iou_after"] > 0.95 > f["iou_before"]
    assert f["scale"][0] == pytest.approx(40 / 30, rel=0.04)
    assert f["scale"][1] == pytest.approx(1.0, rel=0.04)
    assert f["move"][0] == pytest.approx(-6.0, abs=1.0)
    # the rewritten program builds, at the moved centre, into the target's box
    src = mask_fit.apply_scale((tmp / "cand.py").read_text(), f["scale"], "test")
    (tmp / "fitted.py").write_text(src)
    info = generate(tmp / "fitted.py", tmp / "fitted", rig, norm,
                    center_at=np.asarray(f["centre"]) + f["move"])
    size = np.array(info["bbox_max"]) - np.array(info["bbox_min"])
    assert size == pytest.approx([40, 20, 10], rel=0.05)


def test_hull_bbox_bounds_the_part(boxes):
    """The silhouettes' visual hull is an outer bound of the part. The rig's 4 cameras all
    look down from above, so it is tight across (X, Y) but too thick (Z, ~3x for this plate):
    the round-0 fit has to shrink it."""
    tmp, rig, norm = boxes
    lo, hi = mask_fit.hull_bbox(tmp / "target", rig)
    size = hi - lo
    assert np.all(size >= np.array([40, 20, 10]) * 0.97)          # contains the part
    assert np.all(size[:2] <= np.array([40, 20]) * 1.2)            # tight across
    assert ((lo + hi) / 2)[:2] == pytest.approx([0, 0], abs=1.0)


def test_fit_keeps_the_thickness(boxes):
    """Seen from 45 deg above, 'thicker and lower' barely changes the silhouettes. With the
    candidate rasterised straight at the fit resolution, or a scale+centre search, the 10-unit
    plate came out 5-13 % too thick; the face search on matched silhouettes keeps it."""
    tmp, rig, norm = boxes
    f = mask_fit.fit(tmp / "target", tmp / "cand")
    assert f["scale"][2] == pytest.approx(1.0, abs=0.03)
    assert f["move"][2] == pytest.approx(0.0, abs=0.3)
    assert f["iou_after"] > 0.985


def test_depth_only_render_gives_the_same_masks():
    """mask_fit renders depth only (no lights, no colour read-back): same masks and depth."""
    import trimesh
    from cq_render import CQRenderer
    from rig import load_rig, render_rig
    rig = load_rig()
    m = trimesh.creation.cylinder(0.4, 0.6, sections=48)
    with CQRenderer(128, 128) as r:
        a, b = render_rig(r, m, rig), render_rig(r, m, rig, depth_only=True)
    for n in a:
        assert b[n][0] is None
        assert np.array_equal(a[n][1], b[n][1]) and np.array_equal(a[n][2], b[n][2])
