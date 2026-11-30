"""eval3d on awkward but valid solids: the cases that made the ablation score real solids 0
(audit M1/N1/M5) or would have (internal voids). Every expected value is analytic."""
import numpy as np
import pytest
import trimesh

import eval3d


def box(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return trimesh.creation.box(extents=hi - lo,
                                transform=trimesh.transformations.translation_matrix((lo + hi) / 2))


def merged(*meshes):
    m = trimesh.util.concatenate(meshes)
    m.merge_vertices()
    return m


def iou(gt, cand):
    ov, method = eval3d.overlap(gt, cand)
    return eval3d._iou(ov), method


def test_plain_box_is_closed_and_exact():
    a, b = box([0, 0, 0], [2, 1, 1]), box([1, 0, 0], [3, 1, 1])
    assert eval3d.boundary_edges(a) == 0 and eval3d.is_closed(a)
    v, method = iou(a, b)
    assert method == "exact" and v == pytest.approx(1 / 3, abs=1e-9)


def test_ray_matches_exact_booleans():
    a = box([0, 0, 0], [2, 1, 1])
    b = trimesh.creation.cylinder(radius=0.6, height=1.5,
                                  transform=trimesh.transformations.translation_matrix([1.3, .5, .4]))
    exact = eval3d._iou(eval3d.mesh_overlap(a, b))
    ray = eval3d._iou(eval3d.ray_overlap(a, b))
    assert ray == pytest.approx(exact, abs=0.01)


def test_solid_touching_itself_along_an_edge_is_closed_not_open():
    """Two boxes sharing one edge: 4 faces on that edge, not 2-manifold, but closed."""
    m = merged(box([0, 0, 0], [1, 1, 1]), box([1, 1, 0], [2, 2, 1]))
    assert not m.is_watertight                        # what final_eval used to check
    assert eval3d.is_closed(m)
    v, _ = iou(m, m.copy())
    assert v == pytest.approx(1.0, abs=0.01)
    half, _ = iou(m, box([0, 0, 0], [1, 1, 1]))
    assert half == pytest.approx(0.5, abs=0.01)


def test_overlapping_pieces_are_not_counted_twice():
    """GT made of two overlapping boxes (union volume 3, summed volume 4) vs the fused box."""
    gt = trimesh.util.concatenate([box([0, 0, 0], [2, 1, 1]), box([1, 0, 0], [3, 1, 1])])
    assert eval3d.needs_ray(gt)
    v, method = iou(gt, box([0, 0, 0], [3, 1, 1]))
    assert method == "ray" and v == pytest.approx(1.0, abs=0.01)


def test_internal_void_is_subtracted():
    outer, inner = box([0, 0, 0], [4, 4, 4]), box([1, 1, 1], [3, 3, 3])
    inner.invert()                                    # inward-facing shell: a void
    hollow = trimesh.util.concatenate([outer, inner])
    assert eval3d.needs_ray(hollow)
    v, method = iou(hollow, box([0, 0, 0], [4, 4, 4]))
    assert method == "ray" and v == pytest.approx(56 / 64, abs=0.01)


def test_open_mesh_still_gets_no_iou():
    a = box([0, 0, 0], [1, 1, 1])
    open_ = trimesh.Trimesh(a.vertices, a.faces[2:], process=False)   # drop one side
    assert eval3d.boundary_edges(open_) > 0 and not eval3d.is_closed(open_)
    ov, method = eval3d.overlap(a, open_)
    assert ov is None or method == "exact"            # never the ray path for an open mesh
    if ov is None:
        assert method == "none"
