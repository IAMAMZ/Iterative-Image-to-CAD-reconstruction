"""Score RealCAD runs: one row per config (run name / arm), part and stage, under four protocols.

    uv run python realcad_eval.py                                   # runs/*_rc_*, 48 eval parts
    uv run python realcad_eval.py --glob 'runs/*_rcpilot_*' --parts data/realcad/test50_dev.txt
    uv run python realcad_eval.py --external cadrille=DIR           # DIR/<part>.stl, any frame
    uv run python realcad_eval.py --repair       # sensitivity analysis -> results/realcad/repaired
    uv run python realcad_eval.py --cad          # open meshes' aligned IoU on their CAD solids (not the default)

Plan and pre-registered comparisons: results/realcad/PLAN.md. Reads files only; never calls a
model; nothing here reaches the loop.

Stages (refine.py run folders whose targets are data/generated/targets/realcad_*):
  init    the first program: Gemini one-shot from the photos (shared by all arms of a run)
  round0  the state the loop starts from: init after the round-0 --mask-fit, if that was kept
  final   the last kept program (result.json final_dir)
A config is <run name without date and _partN>/<arm>, e.g. rc_img/geo; _partN folders of one
name are merged (a later folder wins for a part).

Protocols:
  reg  3D IoU / Chamfer in the target frame, as final_eval.py (eval3d.evaluate). For image-only
       (VGGT) targets gt.stl was moved there by a camera-only similarity
       (realcad_targets.camera_similarity), so this also carries VGGT's camera error; where
       that registration is degenerate (scale <= 0: a mirror image or a point) reg is left
       out with a note.
  aln  PRIMARY. 3D IoU after a similarity (rotation, translation, one scale) fitted by
       symmetric ICP from 72 starts (the 24 axis-aligned rotations x 3 turns), best by
       Chamfer. Shape only: photos fix no frame, position or size, and VGGT's cameras are off
       by > 30 deg in some view on 34 of the 50 test50 parts, so the registration above can be
       far off. Starts from the prediction as produced (any frame), never from the
       registration, so it is the same procedure for our programs and external predictions.
  cad  cadrille/eval_realcad.py's protocol on the prediction as produced: both bbox-normalised
       to the unit cube, best of the 24 axis-aligned rotations by Chamfer (8192 points), IoU
       there; cad_raw = no rotation. The same protocol gave cadrille 12.75 % on test50
       (cadrille/results/realcad_test50.md). It finds no in-plane turn, so it penalises a
       frame that is not the CAD frame (the VGGT frame is turned about the table normal).
  orc  OpenRealCAD (Sun et al. 2026, arXiv 2608.30617; github sunyh39/RealCAD,
       evaluation/evaluate_ae_cd.py): the GT scaled about the origin so that max |bbox coord|
       = 0.75 (cad_json bounding_box), 2000 surface points each, CD = mean d^2 (gt->pred) +
       mean d^2 (pred->gt), no multiplier, median over valid parts; a prediction beyond
       |coord| 2 is rescaled into it, as theirs. orc_reg: placed in the CAD frame by the
       registration; orc_aln: by the aln similarity. IR = share of parts with no program.
IoU rule (a), as final_eval.py: an open (non-watertight) solid scores IoU 0 in every protocol
(its distances are still reported); a part with no program (refine.py wrote skipped.json, or
the first program never built) scores IoU 0 and counts in IR; a part with no result yet is
"missing" and left out with a warning (rerun it).
Sensitivity analysis (--repair, PLAN.md Deviation 7; rule (a) stays the primary analysis): a
mesh that is open only because of how it was stored (CadQuery's STL export writes zero-area
triangles at the poles of rounded corners; a solid that touches itself along an edge gives that
edge four faces) is made watertight without moving a vertex and scored the same way, if its
CAD solid is valid and closed and the volumes agree (repaired()). Nothing else changes.
"""
import argparse
import csv
import itertools
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import final_eval

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "data"))
RC = ROOT / "data" / "realcad"
PART_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_(?P<base>.+?)(?:_part(?P<n>\d+))?$")
TIE = 0.005                  # |dIoU| <= TIE is a tie (final_eval.py)
N_ORC = 2000                 # OpenRealCAD: points per shape
ORC_NORM = 0.75              # OpenRealCAD / DeepCAD NORM_FACTOR
ORC_SEEDS = 5                # CD averaged over this many samplings (theirs: one)
N_CAD = 8192                 # cadrille protocol: points per shape
N_ICP = 2000                 # points per shape for the alignment
ICP_ITERS = 40
STAGES = ("init", "round0", "final")
QA_ARMS = {"vlm", "hybrid", "gsolver"}   # arms that ask the shared verification questions
                                        # (refine.ARMS[...]["qa"]; checked in the tests)
SETTINGS = {"realcad_test50": "image-only (VGGT cameras + depth, SAM masks)",
            "realcad_test50_gt": "oracle (GT-fit cameras + GT depth, SAM masks)"}
# OpenRealCAD Table 3, "Real-Domain Test" (their 30 % test split of the same 392 printed parts;
# every method there was trained on DeepCAD renders + the other 70 % of the real photos)
PUBLISHED = [("DeepCAD* (DINOv3 encoder)", 0.293, 15.38), ("Img2CAD†", 0.302, 30.77),
             ("CADCrafter† (no DPO)", 0.309, 17.09), ("RealCAD (Sun et al.)", 0.308, 48.72)]
# comparisons named in PLAN.md: (a, stage, b, stage, label); a family is Holm-corrected
PRIMARY = [("rc_img/geo", "final", "rc_img/geo", "round0", "H1 loop gain, image-only"),
           ("rc_img/geo", "final", "rc_img/premise", "final",
            "H2 measured gate vs VLM judge, image-only")]
SECONDARY = [("rc_img/geo", "final", "rc_img/geo", "init", "loop vs Gemini one-shot, image-only"),
             ("rc_img/premise", "final", "rc_img/premise", "round0",
              "VLM-judge loop gain, image-only"),
             ("rc_cam/geo", "final", "rc_img/geo", "final", "H3 oracle vs estimated cameras+depth"),
             ("rc_cam/geo", "final", "rc_cam/geo", "round0", "loop gain, oracle"),
             ("rc_cam/geo", "final", "rc_cam/premise", "final",
              "measured gate vs VLM judge, oracle"),
             ("rc_cam/geo", "final", "rc_campremise/premise", "final",
              "measured gate vs VLM judge, oracle (premise run separately: own round 0)"),
             ("rc_img/geo", "final", "rc_imgvlm/vlm", "final",
              "measured gate vs CADCodeVerify-style judge, image-only (own round 0)")]
ALIGN_TURNS = (0, 30, 60)    # align(): each axis-aligned start also turned by these (deg)
REPAIR_QUALIFY = 1e-3        # --repair: the open mesh's volume within 0.1 % of its CAD solid's
REPAIR_KEEP = 5e-3           # --repair: the repaired mesh's volume within 0.5 % of it


# ------------------------------------------------------------------ geometry
def rotations24():
    """The 24 proper axis-aligned rotations (cadrille/eval_realcad.rotations24, same order)."""
    out = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for r, (c, s) in enumerate(zip(perm, signs)):
                R[r, c] = s
            if np.linalg.det(R) > 0:
                out.append(R)
    return out


def align_starts():
    """align()'s 72 starting rotations: each axis-aligned one after a turn of 0, 30 or 60 deg
    about the prediction's own z. The 24 alone leave up to 45 deg of an arbitrary turn (the
    VGGT frame is turned about the table normal), and ICP missed some of those."""
    out = []
    for R in rotations24():
        for d in ALIGN_TURNS:
            a = np.radians(d)
            Rz = np.array([[np.cos(a), -np.sin(a), 0.0], [np.sin(a), np.cos(a), 0.0], [0, 0, 1]])
            out.append(R @ Rz)
    return out


def unit(m):
    """cadrille's normalisation: bbox centre to 0.5, longest side 1 (eval_realcad.unit)."""
    m = m.copy()
    m.apply_translation(-(m.bounds[0] + m.bounds[1]) / 2)
    m.apply_scale(1.0 / m.extents.max())
    m.apply_translation([0.5, 0.5, 0.5])
    return m


def sample(mesh, n, seed):
    import trimesh
    return np.asarray(trimesh.sample.sample_surface(mesh, n, seed=seed)[0], float)


def chamfer_sq(a, b):
    """mean d^2 (a->b) + mean d^2 (b->a): cadrille's and OpenRealCAD's Chamfer."""
    from scipy.spatial import cKDTree
    d1, _ = cKDTree(b).query(a)
    d2, _ = cKDTree(a).query(b)
    return float(np.mean(d1 ** 2) + np.mean(d2 ** 2))


def iou(a, b):
    """Volume IoU by mesh booleans (eval3d.mesh_overlap); None if the boolean fails."""
    import eval3d
    ov = eval3d.mesh_overlap(a, b)
    if ov is None:
        return None
    inter, va, vb = ov
    return inter / (va + vb - inter) if va + vb - inter > 0 else None


# ------------------------------------------------------------------ export defects (--repair)
def _half_edges(F, nv):
    """Half-edge h = 3f + k runs a[h] -> b[h] (face f, corner k to k + 1). -> a, b and the
    groups of half-edges that lie on the same edge."""
    a, b = F.ravel(), F[:, [1, 2, 0]].ravel()
    key = np.minimum(a, b).astype(np.int64) * nv + np.maximum(a, b)
    order = np.argsort(key, kind="stable")
    return a, b, np.split(order, np.flatnonzero(np.diff(key[order])) + 1)


def _inside_pairs(V, F, a, b, g):
    """Pair the faces on one edge so each pair encloses the solid. Seen down the edge from
    its end a[g[0]], counter-clockwise: an outward face whose half-edge runs along the edge
    has the solid clockwise of it, one running against it counter-clockwise, so the solid
    lies between an "against" face and the next "along" face. -> [(h, h2), ...], or None
    unless the directions alternate (an inconsistently oriented mesh)."""
    ref = a[g[0]]
    p = V[ref]
    ax = V[b[g[0]]] - p
    ax /= np.linalg.norm(ax)
    u = np.cross(ax, [1.0, 0, 0] if abs(ax[0]) < 0.9 else [0, 1.0, 0])
    u /= np.linalg.norm(u)
    w = np.cross(ax, u)                                 # (u, w, ax) right-handed
    r = V[F[g // 3].sum(1) - a[g] - b[g]] - p           # each face's vertex off the edge
    g = g[np.argsort(np.arctan2(r @ w, r @ u))]
    along = a[g] == ref
    if (along == np.roll(along, -1)).any():
        return None
    m = len(g)
    return [(g[i], g[(i + 1) % m]) for i in range(m) if not along[i] and along[(i + 1) % m]]


def repair_mesh(mesh):
    """Make a mesh that is open only in how it is stored watertight, moving no vertex.
    -> (mesh, note) or (None, why not).
    1. Drop the faces with a repeated vertex: zero area, so no surface or volume (CadQuery's
       STL export writes them at the poles of rounded corners; once their vertices are
       merged each leaves a zero-length edge with one face and an edge with four).
    2. At an edge with 4+ faces (the solid touches itself along it), pair the faces so each
       pair encloses the solid, keep one pair on the edge and cut the other pairs' faces in
       two at the edge's midpoint, so each sheet has its own copy of the edge.
    Any other open edge (a hole, a flipped face) is left alone: no mesh is returned."""
    import trimesh
    V = np.asarray(mesh.vertices, float).copy()
    F = np.asarray(mesh.faces, np.int64).copy()
    keep = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    F, notes, cuts = F[keep], [f"dropped {int((~keep).sum())} zero-area faces"], 0
    for _ in range(1000):
        a, b, groups = _half_edges(F, len(V))
        bad = next((g for g in groups if len(g) != 2 or a[g[0]] != b[g[1]]), None)
        if bad is None:
            break
        pairs = _inside_pairs(V, F, a, b, bad) if len(bad) > 2 and len(bad) % 2 == 0 else None
        if not pairs:
            return None, ("; ".join(notes) + f"; an edge with {len(bad)} faces that cannot "
                          "be paired (a hole or a flipped face)")
        add = []
        for pair in pairs[1:]:                          # pairs[0] keeps the edge itself
            V = np.vstack([V, (V[a[pair[0]]] + V[b[pair[0]]]) / 2])
            mid = len(V) - 1
            for h in pair:
                f, k = divmod(int(h), 3)
                x, y, z = F[f, k], F[f, (k + 1) % 3], F[f, (k + 2) % 3]
                F[f] = (x, mid, z)
                add.append((mid, y, z))
            cuts += 1
        F = np.vstack([F, np.array(add, np.int64)])
    else:
        return None, "; ".join(notes) + "; too many edges with 4+ faces"
    if cuts:
        notes.append(f"gave {cuts} touching sheet(s) their own copy of an edge")
    return trimesh.Trimesh(V, F, process=False), "; ".join(notes)


def manifold_ok(mesh) -> bool:
    """Does manifold3d, the engine behind iou(), take this mesh? trimesh's boolean does not
    check, and a mesh manifold3d rejects gives an empty intersection (IoU 0)."""
    import manifold3d as m3
    m = m3.Manifold(mesh=m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                                 tri_verts=np.asarray(mesh.faces, np.uint32)))
    return m.status() == m3.Error.NoError


def repaired(pred, step):
    """--repair (PLAN.md Deviation 7). -> (watertight mesh, note) or (None, why it keeps 0).
    Qualifies: an open mesh whose CAD solid (`step`, written next to it by generate_solid)
    passes the pipeline's check_solid with every shell closed, and whose volume is within
    REPAIR_QUALIFY of that solid's. Used only if repair_mesh's result is watertight, a
    positive volume, taken by manifold3d, and within REPAIR_KEEP of the solid's volume."""
    if step is None or not Path(step).exists():
        return None, "no CAD solid next to the mesh"
    try:
        import cadquery as cq
        from OCP.BRep import BRep_Tool
        from generate_solid import check_solid
        shape = cq.importers.importStep(str(step)).val()
        vol = check_solid(shape)["volume"]
        if not all(BRep_Tool.IsClosed_s(s.wrapped) for s in shape.Shells()):
            return None, "the CAD solid has an open shell"
    except Exception as e:  # noqa: BLE001
        return None, f"the CAD solid does not pass check_solid ({type(e).__name__}: {str(e)[:80]})"
    ratio = pred.volume / vol
    if abs(ratio - 1) > REPAIR_QUALIFY:
        return None, f"mesh volume {ratio:.4f} x the CAD solid's: open, not only in storage"
    fixed, note = repair_mesh(pred)
    if fixed is None:
        return None, note
    if not (fixed.is_watertight and fixed.is_volume and manifold_ok(fixed)):
        return None, note + "; still not a closed volume manifold3d takes"
    if abs(fixed.volume / vol - 1) > REPAIR_KEEP:
        return None, note + f"; the volume moved to {fixed.volume / vol:.4f} x the CAD solid's"
    return fixed, note


def umeyama(src, dst):
    """(s, R, t) minimising sum |s R src + t - dst|^2 (Umeyama 1991), proper rotation."""
    ms, md = src.mean(0), dst.mean(0)
    xs, xd = src - ms, dst - md
    U, D, Vt = np.linalg.svd(xd.T @ xs / len(src))
    S = np.eye(3)
    S[2, 2] = np.sign(np.linalg.det(U @ Vt)) or 1.0
    R = U @ S @ Vt
    var = (xs ** 2).sum() / len(src)
    s = float(np.trace(np.diag(D) @ S) / var) if var > 0 else 1.0
    return s, R, md - s * R @ ms


def icp_similarity(P, G, s, R, t, iters=ICP_ITERS):
    """Symmetric point-to-point ICP with one scale: every pred point to its nearest GT point
    AND every GT point to its nearest pred point, so shrinking onto a part of the GT costs as
    much as missing it. -> (s, R, t, Chamfer) at the best iterate."""
    from scipy.spatial import cKDTree
    tg = cKDTree(G)
    best = None
    for _ in range(iters):
        with np.errstate(all="ignore"):        # macOS BLAS flags spurious matmul warnings
            Q = s * P @ R.T + t
        if not np.isfinite(Q).all():
            break
        d1, j = tg.query(Q)
        d2, i = cKDTree(Q).query(G)
        cd = float(np.mean(d1 ** 2) + np.mean(d2 ** 2))
        if best is not None and cd >= best[3] - 1e-9:
            break
        best = (s, R, t, cd)
        with np.errstate(all="ignore"):
            s, R, t = umeyama(np.vstack([P, P[i]]), np.vstack([G[j], G]))
        if not (np.isfinite(s) and s > 0 and np.isfinite(R).all() and np.isfinite(t).all()):
            break
    return best


def align(pred, gt, seed=0):
    """Similarity placing `pred` on `gt` (both trimesh, any frames): ICP from the 72 starts
    of align_starts() (bbox centres and longest sides matched first), best by Chamfer.
    Works in the GT's bbox-normalised frame. -> (4x4 matrix pred -> gt frame, info)"""
    cg, eg = (gt.bounds[0] + gt.bounds[1]) / 2, float(gt.extents.max())
    cp, ep = (pred.bounds[0] + pred.bounds[1]) / 2, float(pred.extents.max())
    G = (sample(gt, N_ICP, seed) - cg) / eg
    P = (sample(pred, N_ICP, seed + 1) - cg) / eg
    cpn, s0 = (cp - cg) / eg, eg / ep
    best = None
    for k, R0 in enumerate(align_starts()):
        r = icp_similarity(P, G, s0, R0, -s0 * R0 @ cpn)
        if r is not None and (best is None or r[3] < best[0][3]):
            best = (r, k)
    if best is None:
        raise ValueError("alignment failed (non-finite geometry)")
    (s, R, t, cd), k = best
    # x_gt = eg * (s R (x - cg) / eg + t) + cg  ->  a 4x4 similarity in the GT's frame
    M = np.eye(4)
    M[:3, :3] = s * R
    M[:3, 3] = eg * t + cg - s * R @ cg
    return M, {"aln_scale": s, "aln_start": k, "aln_cd_norm": cd}


# ------------------------------------------------------------------ frames
def split_dir(target: Path) -> Path:
    info = json.loads((target / "internal" / "info.json").read_text())
    return RC / info["source"].split("/", 1)[1]        # "realcad/test50" -> data/realcad/test50


def to_cad(target: Path):
    """-> function mapping target-frame points to the CAD frame of data/realcad/<split>/meshes
    (the cad_json units). GT-fit splits: the target is the CAD frame in mm, turned so that the
    table normal is +Z (info.json frame_rotation, x_target = R x_cad). Image-only (VGGT)
    splits: the inverse of the camera-only similarity realcad_targets.py used for gt.stl;
    raises if that similarity is degenerate (scale <= 0: a mirror image, or one camera)."""
    import realcad_targets as rt
    info = json.loads((target / "internal" / "info.json").read_text())
    if info.get("units") == "mm":
        Rf = np.asarray(info.get("frame_rotation", np.eye(3)), float)
        return lambda p: (np.asarray(p, float) @ Rf) / rt.MM_PER_M
    al = info.get("gt_alignment") or {}
    ref = json.loads((ROOT / al["from"]).read_text()) if al.get("from") else None
    if ref is None:
        raise ValueError(f"{target.name}: no GT-fit poses to register the VGGT frame")
    pose = json.loads((split_dir(target) / "poses" / f"{target.name}.json").read_text())
    s, R, t, _ = rt.camera_similarity(ref["views"], pose["views"])
    if not np.isfinite(s) or s <= 0:
        raise ValueError(f"degenerate camera registration (scale {s:.3g}; one camera, or "
                         "VGGT cameras that only fit the GT ones mirrored)")
    c, k = np.asarray(ref["centre"], float), float(ref["scale"])
    return lambda p: (((np.asarray(p, float) / rt.VGGT_RADIUS) - t) @ R / s) / k + c


def gt_cad(part: str, split: Path):
    import trimesh
    return trimesh.load(split / "meshes" / f"{part}.stl", force="mesh")


def orc_factor(part: str, split: Path) -> float:
    """OpenRealCAD's GT scale: NORM_FACTOR / max |cad_json bbox coord| (about the origin)."""
    rel = next(l.strip() for l in (split / "ids.txt").read_text().split() if l.strip().endswith(part))
    bb = json.loads((RC / "cad_json" / f"{rel}.json").read_text())["properties"]["bounding_box"]
    box = np.array([[bb["max_point"][a] for a in "xyz"], [bb["min_point"][a] for a in "xyz"]])
    return ORC_NORM / float(np.abs(box).max())


def orc_cd(gt, pred, f):
    """OpenRealCAD Chamfer of two CAD-frame meshes, mean over ORC_SEEDS samplings."""
    out = []
    for seed in range(ORC_SEEDS):
        a = sample(gt, N_ORC, 100 + seed) * f
        b = sample(pred, N_ORC, 200 + seed) * f
        if np.abs(b).max() > 2:                 # their normalize_pc for out-of-bound output
            b = b / np.abs(b).max()
        out.append(chamfer_sq(a, b))
    return float(np.mean(out))


def cadrille_protocol(gt, pred):
    """eval_realcad._worker: (IoU raw, IoU aligned, Chamfer x1000 aligned)."""
    g, pm = unit(gt), unit(pred)
    raw = iou(g, pm)
    best = None
    for R in rotations24():
        T = np.eye(4)
        T[:3, :3] = R
        c = pm.copy()
        c.apply_transform(T)
        c = unit(c)
        cd = chamfer_sq(sample(g, N_CAD, 7), sample(c, N_CAD, 8))
        if best is None or cd < best[0]:
            best = (cd, c)
    return raw, iou(g, best[1]), best[0] * 1000


# ------------------------------------------------------------------ scoring one candidate
def score_candidate(job):
    """job = (target dir or None, candidate mesh path, part, split dir, frame[, repair[, cad]])
    -> metrics. frame "target": the mesh is in the target frame (refine.py output); "free":
    unknown frame (an external prediction): only the frame-free protocols apply. repair:
    the --repair sensitivity analysis (repaired()); `watertight` stays the mesh's own. cad: --cad,
    an open mesh's iou_aln is taken on its CAD solid (data/cad_iou.py) instead of scoring 0."""
    import trimesh
    import eval3d
    target, mesh_path, part, split, frame = job[:5]
    repair = len(job) > 5 and bool(job[5])
    cad = len(job) > 6 and bool(job[6])
    split = Path(split)
    out = {}
    try:
        pred = trimesh.load(mesh_path, force="mesh")
        g = gt_cad(part, split)
        closed, gt_closed = bool(pred.is_watertight), bool(g.is_watertight)
        out.update(watertight=closed, gt_watertight=gt_closed)
        if repair and not closed:        # only refine.py's solid.stl has its solid.step
            step = Path(mesh_path).with_name("solid.step") if frame == "target" else None
            fixed, out["repair"] = repaired(pred, step)
            if fixed is not None:
                pred, closed, out["repaired"] = fixed, True, True
        zero = (lambda v: None) if not gt_closed else (lambda v: v if closed else 0.0)
        if frame == "target":            # target-frame protocols; their failure (e.g. a
            try:                         # VGGT frame with one camera) leaves the others
                with np.errstate(all="ignore"):
                    v = to_cad(Path(target))(pred.vertices)
                if not np.isfinite(v).all():
                    raise ValueError("the camera registration needs 2+ cameras")
                p_reg = pred.copy()
                p_reg.vertices = v
                out["orc_reg"] = orc_cd(g, p_reg, orc_factor(part, split))
                m = eval3d.evaluate(Path(target), Path(mesh_path).parent)
                i3 = m.get("iou3d")
                if out.get("repaired") and not (Path(target) / "solid.step").exists():
                    # evaluate() read the stored (open) mesh; same mesh-GT overlap, repaired
                    gt_t = Path(target) / "gt.stl"
                    gt_t = gt_t if gt_t.exists() else Path(target) / "solid.stl"
                    i3 = iou(trimesh.load(gt_t, force="mesh"), pred)
                out.update(iou_reg=zero(i3 if i3 is not None else 0.0),
                           chamfer_reg=m.get("chamfer_x1000"))
            except Exception as e:  # noqa: BLE001
                out["note"] = f"no target-frame scores ({type(e).__name__}: {str(e)[:100]})"
        # the frame-free protocols start from the prediction as produced, never from the
        # registration above: it can mirror the mesh (scale < 0) and it uses GT-fit cameras
        M, info = align(pred, g)
        p_al = pred.copy()
        p_al.apply_transform(M)
        a = iou(g, p_al) if closed and gt_closed else None
        out.update(info, iou_aln=zero(0.0 if a is None else a),
                   orc_aln=orc_cd(g, p_al, orc_factor(part, split)))
        step = Path(mesh_path).with_name("solid.step")
        if cad and gt_closed and (not closed or a is None) and frame == "target" and step.exists():
            sys.path.insert(0, str(ROOT / "data"))   # --cad: same alignment, IoU on the solids
            import cad_iou
            r = cad_iou.aln_cad_mesh(pred, step, part)
            out.update(iou_aln=r["aln_cad"] or 0.0, cad_scored=r["status"])
        raw, cad, cd = cadrille_protocol(g, pred) if closed and gt_closed else (None, None, None)
        out.update(iou_cad=zero(0.0 if cad is None else cad),
                   iou_cad_raw=zero(0.0 if raw is None else raw), cd_cad_x1000=cd)
    except Exception as e:  # noqa: BLE001 - one bad part must not stop the evaluation
        out["note"] = f"score failed: {type(e).__name__}: {str(e)[:160]}"
    return out


# ------------------------------------------------------------------ run discovery
def run_configs(glob: str):
    """{run base name: [run dirs, oldest first]} (_partN merged into their base)."""
    out = defaultdict(list)
    for d in sorted(ROOT.glob(glob)):
        m = PART_RE.match(d.name)
        if d.is_dir() and m and (d / "config.json").exists():
            out[m["base"]].append(d)
    return dict(out)


def _usage_cost(u, prices):
    import vertex_ai
    return vertex_ai.cost_usd(u.get("prompt_tokens"), u.get("output_tokens"), prices)


def part_state(run: Path, part: str, arm: str, prices):
    """-> dict(status ok|invalid|missing, reason, dirs {stage: candidate dir}, costs)."""
    pd = run / "parts" / part
    skipped = pd / "internal" / "skipped.json"
    st = {"run": run.name, "dirs": {}, "reason": None}
    init_meta = pd / "init" / "internal" / "init.json"
    # the shared first program is paid for even when the part ends up invalid
    tr = json.loads(init_meta.read_text()).get("transcript", []) if init_meta.exists() else []
    c_init = _usage_cost({"prompt_tokens": sum(t.get("prompt_tokens") or 0 for t in tr),
                          "output_tokens": sum(t.get("output_tokens") or 0 for t in tr)}, prices)
    no_arm = dict(cost_init=c_init, cost_arm=0.0, cost_questions=0.0)
    if skipped.exists():
        return dict(st, status="invalid", reason=json.loads(skipped.read_text())["reason"],
                    **no_arm)
    init_ok = init_meta.exists() and json.loads(init_meta.read_text()).get("ok")
    res = pd / arm / "result.json"
    if not res.exists():
        if init_meta.exists() and not init_ok:
            return dict(st, status="invalid", reason="no valid first program", **no_arm)
        return dict(st, status="missing")
    r = json.loads(res.read_text())
    final = Path(r["final_dir"])
    final = final if final.is_absolute() else res.parent / final
    final = final_eval.relocated(final, run)     # the run folder may have moved
    first = json.loads((pd / arm / "log.jsonl").read_text().splitlines()[0])
    fit_kept = bool((first.get("mask_fit") or {}).get("kept"))
    st["dirs"] = {"init": pd / "init", "round0": pd / arm / "init_fit" if fit_kept else pd / "init",
                  "final": final}
    # costs: the arm's own calls + the shared first program (+ the questions, for qa arms)
    c_arm = _usage_cost(r, prices)
    uf, qf = pd / "internal" / "usage.json", pd / "questions.json"
    c_q = None
    if qf.exists():
        qu = json.loads(qf.read_text()).get("usage")
        if qu:
            c_q = _usage_cost(qu, prices)
        elif uf.exists():
            u = json.loads(uf.read_text())
            if "after_questions" in u and "after_init" in u:
                c_q = _usage_cost({k: u["after_questions"][k] - u["after_init"][k]
                                   for k in ("prompt_tokens", "output_tokens")}, prices)
    st.update(status="ok", stop=r.get("stop"), rounds_run=r.get("rounds_run"),
              logged_iou3d=r.get("iou3d"), wall_minutes=(r.get("wall_seconds") or 0) / 60,
              cost_init=c_init, cost_arm=c_arm, cost_questions=c_q)
    return st


def stage_cost(st, stage, qa_arm):
    """USD spent to get this stage: init/round0 = the first program only (Gemini one-shot);
    final = that + the arm's own calls + (question arms) the shared question calls. None if
    the run has no price table."""
    if st.get("cost_init") is None:
        return None
    if stage != "final":
        return st["cost_init"]
    if st.get("cost_arm") is None:
        return None
    return st["cost_init"] + st["cost_arm"] + ((st.get("cost_questions") or 0) if qa_arm else 0)


SEP_MIN = 25.0    # deg: certificate v2 (data/realcad_input_check.py) wants cameras this far apart


def _cam_classes():
    """part -> camera class (good / aliased / wrong / 1 view) from results/realcad/input_check.csv.
    Uses the GT-fit cameras: an analysis stratum, never a decision."""
    f = ROOT / "results" / "realcad" / "input_check.csv"
    if not f.exists():
        return {}
    with open(f) as fh:
        return {r["part"]: r.get("cam_class") for r in csv.DictReader(fh)}


def part_meta(part: str, _cls={}):
    """Facts about the photos of a part, for strata. GT-free: VGGT's self-check flag and the
    smallest angle between two of its cameras (min_sep_deg). Analysis only: the camera class."""
    pose = json.loads((RC / "test50" / "poses" / f"{part}.json").read_text())
    q = pose.get("quality", {})
    gt95 = {l.strip().split("/")[-1] for l in (RC / "test50_gt95" / "ids.txt").read_text().split()}
    Rs = [np.asarray(v["c2w"], float)[:3, :3] for v in pose["views"].values()]
    seps = [float(np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1))))
            for a, b in itertools.combinations(Rs, 2)]
    if not _cls:
        _cls.update(_cam_classes() or {"": None})
    return {"vggt_flag": q.get("flag"), "gt95": part in gt95,
            "min_sep_deg": round(min(seps), 1) if seps else None, "cam_class": _cls.get(part)}


# ------------------------------------------------------------------ statistics
def boot_ci(d, n=10000, seed=0):
    rng = np.random.default_rng(seed)
    means = rng.choice(d, (n, len(d)), replace=True).mean(1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired(a: dict, b: dict):
    """a, b: {part: value}. -> stats of a - b over the parts both have."""
    common = sorted(p for p in set(a) & set(b) if a[p] is not None and b[p] is not None)
    if len(common) < 2:
        return None
    d = np.array([a[p] - b[p] for p in common])
    out = {"n": len(common), "mean": float(d.mean()), "median": float(np.median(d)),
           "wins": int((d > TIE).sum()), "ties": int((abs(d) <= TIE).sum()),
           "losses": int((d < -TIE).sum()), "ci": boot_ci(d), "p": None}
    try:
        from scipy.stats import wilcoxon
        if np.any(d != 0) and len(common) >= 5:
            out["p"] = float(wilcoxon(d).pvalue)
    except Exception:  # noqa: BLE001
        pass
    return out


def holm(ps):
    """Holm-Bonferroni adjusted p-values (None stays None)."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    out, run = [None] * len(ps), 0.0
    for k, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (len(idx) - k) * p))
        out[i] = run
    return out


def fmt(x, f="{:.3f}"):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f.format(x)


def cadrille_published(parts):
    """cadrille's per-part test50 scores (cadrille/results/realcad_test50.md, eval_realcad
    protocol) -> {part: (IoU aligned, IoU raw)} as fractions."""
    f = ROOT / "cadrille" / "results" / "realcad_test50.md"
    out = {}
    for line in f.read_text().splitlines():
        m = re.match(r"\|\s*(\d{8})\s*\|\s*(yes|no)\s*\|\s*([\d.]+|–|-)?\s*\|[^|]*\|\s*([\d.]+|–|-)?\s*\|", line)
        if m and m[1] in parts and m[2] == "yes":
            out[m[1]] = (float(m[3]) / 100, float(m[4]) / 100)
    return out


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--glob", default="runs/*_rc_*")
    ap.add_argument("--parts", type=Path, default=RC / "test50_eval.txt")
    ap.add_argument("--out", type=Path, default=None,
                    help="default results/realcad, or results/realcad/repaired with --repair")
    ap.add_argument("--external", action="append", default=[], metavar="NAME=DIR",
                    help="extra predictions DIR/<part>.stl (or <part>_raw.stl) in any frame, "
                         "scored with the frame-free protocols only (aln, cad, orc_aln)")
    ap.add_argument("--repair", action="store_true",
                    help="sensitivity analysis (PLAN.md Deviation 7): score meshes that are "
                         "open only in how they were stored as repaired (see repaired())")
    ap.add_argument("--cad", action="store_true",
                    help="aligned IoU of an open (non-watertight) mesh on its CAD solid (solid.step, OpenCASCADE "
                         "booleans, data/cad_iou.py) instead of 0; off = the paper's strict rule")
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    if args.out is None:
        args.out = ROOT / "results" / "realcad" / ("repaired" if args.repair else "") / ("cad" if args.cad else "")
    parts = [l.strip() for l in args.parts.read_text().splitlines() if l.strip()]

    rows, jobs, missing = [], {}, defaultdict(list)
    for base, runs in run_configs(args.glob).items():
        cfgs = [json.loads((r / "config.json").read_text()) for r in runs]
        prices = next((c["prices"] for c in reversed(cfgs) if c.get("prices")), None)
        arms = list(dict.fromkeys(a for c in cfgs for a in c.get("arms", [])))
        for arm in arms:
            for part in parts:
                st = {"status": "missing"}
                for run in runs:                 # a later _partN wins
                    s = part_state(run, part, arm, prices)
                    if s["status"] != "missing":
                        st = s
                if st["status"] == "missing":
                    missing[f"{base}/{arm}"].append(part)
                    continue
                run = next(r for r in runs if r.name == st["run"])
                cfg = json.loads((run / "config.json").read_text())
                target = Path(cfg["targets"][part])
                target = target if target.is_absolute() else ROOT / target
                setting = target.parent.name
                bbox = run / "parts" / part / "internal" / "bbox.json"
                base_row = {"config": f"{base}/{arm}", "run": run.name, "arm": arm, "part": part,
                            "setting": setting, "status": st["status"], "reason": st["reason"],
                            "bbox_source": json.loads(bbox.read_text()).get("source")
                            if bbox.exists() else None, **part_meta(part)}
                for stage in STAGES:
                    row = dict(base_row, stage=stage)
                    if st["status"] in ("ok", "invalid"):   # an invalid part still cost its call
                        row["cost_usd"] = stage_cost(st, stage, arm in QA_ARMS)
                    if st["status"] == "ok":
                        row.update({k: st.get(k) for k in ("stop", "rounds_run", "wall_minutes",
                                                            "logged_iou3d")})
                        d = st["dirs"][stage]
                        key = str(d / "solid.stl")
                        jobs[key] = (str(target), key, part, str(split_dir(target)), "target",
                                     args.repair, args.cad)
                        row["_job"] = key
                    rows.append(row)
    for spec in args.external:
        name, d = spec.split("=", 1)
        for part in parts:
            f = next((p for p in (Path(d) / f"{part}.stl", Path(d) / f"{part}_raw.stl") if p.exists()), None)
            row = {"config": f"ext/{name}", "arm": name, "part": part, "setting": "any",
                   "stage": "final", **part_meta(part),
                   "status": "ok" if f else "invalid", "reason": None if f else "no mesh"}
            if f:
                jobs[str(f)] = (None, str(f), part, str(RC / "test50"), "free", args.repair)
                row["_job"] = str(f)
            rows.append(row)

    print(f"scoring {len(jobs)} candidates for {len(rows)} rows ...", flush=True)
    keys = list(jobs)
    with ProcessPoolExecutor(args.jobs) as ex:
        res = dict(zip(keys, ex.map(score_candidate, [jobs[k] for k in keys])))
    for r in rows:
        if "_job" in r:
            r.update(res[r.pop("_job")])
        elif r["status"] == "invalid":       # no program: overlap 0 (rule a), no distances
            r.update(iou_reg=0.0, iou_aln=0.0, iou_cad=0.0, iou_cad_raw=0.0)

    args.out.mkdir(parents=True, exist_ok=True)
    cols = ["config", "setting", "stage", "part", "run", "arm", "status", "reason", "iou_aln",
            "iou_reg", "iou_cad", "iou_cad_raw", "orc_aln", "orc_reg", "chamfer_reg",
            "cd_cad_x1000", "aln_scale", "aln_start", "watertight", "gt_watertight",
            "logged_iou3d", "vggt_flag", "gt95", "min_sep_deg", "cam_class", "bbox_source",
            "stop", "rounds_run",
            "wall_minutes", "cost_usd", "note"] + (["repaired", "repair"] if args.repair else []) + (["cad_scored"] if args.cad else [])
    with open(args.out / "realcad_eval.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["config"], r["stage"], r["part"])))
    write_readme(args, rows, parts, missing)


def write_readme(args, rows, parts, missing):
    repair = getattr(args, "repair", False)       # --repair: sensitivity analysis
    by = defaultdict(list)
    for r in rows:
        by[(r["config"], r["stage"])].append(r)
    val = lambda cfg, st, k: {r["part"]: r.get(k) for r in by.get((cfg, st), [])}
    cad_pub = cadrille_published(set(parts))
    L = [f"# RealCAD evaluation ({args.glob}, {len(parts)} parts in {args.parts.name})", "",
         "Every program re-scored offline against the hidden GT. Protocols: see `realcad_eval.py`. "
         "**aln** (primary) = 3D IoU after a similarity alignment (shape only); reg = in the "
         "target frame; cad = cadrille's RealCAD protocol; orc = OpenRealCAD's Chamfer "
         "(median, lower is better). IoU rule (a): an open solid or a part with no program "
         f"scores 0. Ties: |Δ| ≤ {TIE}.", ""]
    if repair:
        L[0] = L[0].replace("# RealCAD evaluation", "# RealCAD evaluation, sensitivity analysis: "
                                                     "export defects repaired")
        L += ["**Sensitivity analysis (PLAN.md Deviation 7), not the primary results.** Same "
              "scorer with one change: a mesh that fails the watertight check only because of "
              "how it was stored (zero-area triangles from CadQuery's STL export; a solid "
              "touching itself along an edge) is made watertight without moving a vertex and "
              "scored the same way, if its CAD solid passes `check_solid` with every shell "
              f"closed and the volumes agree within {100 * REPAIR_QUALIFY:g} %. Every other "
              "prediction keeps its primary score; the predictions this changed are listed "
              "under *Repaired meshes*. `open` below counts the meshes still scored 0.", ""]
    settings = sorted({r["setting"] for r in rows})
    for s in settings:
        L += [f"## {SETTINGS.get(s, s)}", "",
              "| method | stage | n | IoU aln mean [95% CI] | median | IoU reg | IoU cad | "
              "orc mCD aln | orc mCD reg | IR % | open | $/part | min/part |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        if cad_pub and s == "realcad_test50":     # photos only: it has no oracle-camera row
            v = [x[0] for x in cad_pub.values()]
            L.append(f"| cadrille (photos, one-shot; cadrille/results) | – | {len(v)} | – | – | – | "
                     f"{np.mean(v):.3f} | – | – | 0 | – | – | – |")
        for (cfg, st), rs in sorted(by.items()):
            if rs[0]["setting"] != s and not cfg.startswith("ext/"):
                continue
            if cfg.startswith("ext/") and s != settings[0]:
                continue
            a = [r["iou_aln"] for r in rs if r.get("iou_aln") is not None]
            ci = boot_ci(np.array(a)) if len(a) > 1 else None
            med = lambda k: (np.median([r[k] for r in rs if r.get(k) is not None])
                             if any(r.get(k) is not None for r in rs) else None)
            mean = lambda k: (np.mean([r[k] for r in rs if r.get(k) is not None])
                              if any(r.get(k) is not None for r in rs) else None)
            inv = sum(r["status"] == "invalid" for r in rs)
            L.append(f"| {cfg} | {st} | {len(rs)} | {fmt(np.mean(a) if a else None)} "
                     f"[{fmt(ci[0] if ci else None)}, {fmt(ci[1] if ci else None)}] | "
                     f"{fmt(np.median(a) if a else None)} | {fmt(mean('iou_reg'))} | "
                     f"{fmt(mean('iou_cad'))} | {fmt(med('orc_aln'), '{:.4f}')} | "
                     f"{fmt(med('orc_reg'), '{:.4f}')} | {100 * inv / len(rs):.1f} | "
                     f"{sum(r.get('watertight') is False and not r.get('repaired') for r in rs)} | "
                     f"{fmt(mean('cost_usd'), '{:.2f}')} | "
                     f"{fmt(mean('wall_minutes'), '{:.1f}') if st == 'final' else '–'} |")
        L.append("")

    def comp_table(specs, title, correct):
        out, ps = [], []
        for a, sa, b, sb, label in specs:
            for key in ("iou_aln", "iou_reg"):
                st = paired(val(a, sa, key), val(b, sb, key))
                if st:
                    out.append((label, f"{a} {sa} − {b} {sb}", key, st))
                    ps.append(st["p"] if key == "iou_aln" else None)
        if not out:
            return []
        adj = holm(ps) if correct else [None] * len(ps)
        T = [f"## {title}", "", "| comparison | Δ | metric | n | mean Δ [95% CI] | W / T / L | "
             "Wilcoxon p | Holm p |", "|---|---|---|---|---|---|---|---|"]
        for (label, what, key, st), hp in zip(out, adj):
            T.append(f"| {label} | {what} | {key} | {st['n']} | {st['mean']:+.3f} "
                     f"[{st['ci'][0]:+.3f}, {st['ci'][1]:+.3f}] | {st['wins']} / {st['ties']} / "
                     f"{st['losses']} | {fmt(st['p'])} | {fmt(hp)} |")
        return T + [""]

    L += comp_table(PRIMARY, "Pre-registered primary comparisons (Holm over the aln tests)", True)
    L += comp_table(SECONDARY, "Secondary comparisons (no correction)", False)

    # strata: GT-free facts about each part's photos and measurements
    L += ["## Strata (final, IoU aln mean)", "",
          "VGGT flag: its own photo-only self-check (`data/realcad/test50/poses`). Start box: "
          "`hull` = the silhouettes' visual hull; `depth` = fallback when the hull was empty "
          "(cameras and masks contradict each other) or had < 2 views. Camera separation: the "
          "smallest angle between two VGGT cameras (GT-free; the photos were taken from "
          "different sides). Camera class: `data/realcad_input_check.py` (uses the GT-fit "
          "cameras, analysis only).", "",
          "| config | stratum | n | IoU aln | round0 | Δ (final − round0) |", "|---|---|---|---|---|---|"]
    for (cfg, st), rs in sorted(by.items()):
        if st != "final" or cfg.startswith("ext/"):
            continue
        r0 = val(cfg, "round0", "iou_aln")
        groups = defaultdict(list)
        for r in rs:
            groups[f"VGGT {r['vggt_flag']}"].append(r)
            groups[f"start box {r['bbox_source']}"].append(r)
            groups["gt95 subset" if r["gt95"] else "outside gt95"].append(r)
            groups[f"cameras {'≥' if (r.get('min_sep_deg') or 0) >= SEP_MIN else '<'} "
                   f"{SEP_MIN:g} deg apart"].append(r)
            groups[f"camera class {r.get('cam_class')} (uses GT)"].append(r)
        for g, grs in sorted(groups.items()):
            a = [r["iou_aln"] for r in grs if r.get("iou_aln") is not None]
            b = [r0[r["part"]] for r in grs if r0.get(r["part"]) is not None]
            dd = [r["iou_aln"] - r0[r["part"]] for r in grs
                  if r.get("iou_aln") is not None and r0.get(r["part"]) is not None]
            L.append(f"| {cfg} | {g} | {len(grs)} | {fmt(np.mean(a) if a else None)} | "
                     f"{fmt(np.mean(b) if b else None)} | {fmt(np.mean(dd) if dd else None, '{:+.3f}')} |")
    L.append("")

    # abstain policy (secondary, GT-free): refine only when the measurements look consistent
    L += ["## Abstain policy (secondary)", "",
          "When a part's measurements fail a GT-free check, fall back instead of keeping the "
          "loop's final edit — either to `round0` (after the round-0 silhouette fit) or to "
          "`init` (Gemini one-shot before any camera-dependent fit). Certificate v1 "
          "(pre-registered): VGGT flag `ok` and a non-empty visual hull (start box from the "
          f"hull). v2 (added before any evaluation run, see Deviations): v1 and every two VGGT "
          f"cameras at least {SEP_MIN:g} deg apart.", "",
          "| config | certificate | n | final | round0 | init | abstain → round0 | "
          "abstain → init | parts abstained |", "|---|---|---|---|---|---|---|---|---|"]
    for (cfg, st), rs in sorted(by.items()):
        if st != "final" or cfg.startswith("ext/"):
            continue
        r0 = val(cfg, "round0", "iou_aln")
        ini = val(cfg, "init", "iou_aln")
        for cert in ("v1", "v2"):
            pol_r0, pol_ini, n_ab, fin, rr0, rini = [], [], 0, [], [], []
            for r in rs:
                p = r["part"]
                if r.get("iou_aln") is None or r0.get(p) is None or ini.get(p) is None:
                    continue
                bad = r["vggt_flag"] != "ok" or r["bbox_source"] == "depth"
                if cert == "v2":
                    bad = bad or (r.get("min_sep_deg") or 0) < SEP_MIN
                bad = bad and r["setting"] == "realcad_test50"
                n_ab += bad
                pol_r0.append(r0[p] if bad else r["iou_aln"])
                pol_ini.append(ini[p] if bad else r["iou_aln"])
                fin.append(r["iou_aln"])
                rr0.append(r0[p])
                rini.append(ini[p])
            if pol_r0:
                L.append(f"| {cfg} | {cert} | {len(pol_r0)} | {np.mean(fin):.3f} | "
                         f"{np.mean(rr0):.3f} | {np.mean(rini):.3f} | {np.mean(pol_r0):.3f} | "
                         f"{np.mean(pol_ini):.3f} | {n_ab} |")
    L.append("")

    L += ["## Published numbers on the same dataset (not head-to-head)", "",
          "OpenRealCAD Table 3, real-domain test: their 30 % test split of the same 392 printed "
          "parts (not released; we use test50, a different subset), methods trained on DeepCAD "
          "renders plus the other 70 % of these real photos; ours uses none of them. Same "
          "Chamfer convention as our `orc` columns (DeepCAD's evaluate_ae_cd.py); their models "
          "predict in the canonical frame, so compare with `orc mCD reg` for the oracle "
          "setting and with `orc mCD aln` otherwise (stated alignment).", "",
          "| method | mCD ↓ | IR % ↓ |", "|---|---|---|"]
    L += [f"| {m} | {cd:.3f} | {ir:.2f} |" for m, cd, ir in PUBLISHED]
    if cad_pub:
        L += ["", f"cadrille on these {len(cad_pub)} parts (same photos, eval_realcad protocol = our "
              f"`cad` column): IoU aligned {np.mean([v[0] for v in cad_pub.values()]):.3f}, raw "
              f"{np.mean([v[1] for v in cad_pub.values()]):.3f}."]

    notes = [f"- {r['config']} {r['stage']} {r['part']}: {r['note']}" for r in rows if r.get("note")]
    notes += [f"- {r['config']} {r['part']}: no program ({r['reason']})" for r in rows
              if r["status"] == "invalid" and r["stage"] == "final"]
    notes += [f"- {c}: missing {', '.join(ps)} (still running, or crashed: rerun as _partN)"
              for c, ps in missing.items() if ps]
    drift = [abs(r["iou_reg"] - r["logged_iou3d"]) for r in rows if r["stage"] == "final"
             and r.get("iou_reg") and r.get("logged_iou3d") is not None and r.get("watertight")]
    if repair:
        rep = sorted((r for r in rows if r.get("repaired")),
                     key=lambda r: (r["setting"], r["part"], r["config"], STAGES.index(r["stage"])))
        kept0 = sorted((r for r in rows if r.get("watertight") is False and not r.get("repaired")),
                       key=lambda r: (r["setting"], r["part"], r["config"], r["stage"]))
        L += ["", "## Repaired meshes", "",
              f"{len(rep)} predictions scored as repaired; {len(kept0)} open meshes keep their 0.",
              "", "| config | stage | part | IoU aln | repair |", "|---|---|---|---|---|"]
        L += [f"| {r['config']} | {r['stage']} | {r['part']} | {fmt(r.get('iou_aln'))} | "
              f"{r.get('repair')} |" for r in rep]
        if kept0:
            L += ["", "| config | stage | part | keeps 0 because |", "|---|---|---|---|"]
            L += [f"| {r['config']} | {r['stage']} | {r['part']} | {r.get('repair')} |"
                  for r in kept0]
    L += ["", "## Checks", "",
          f"- recomputed vs logged 3D IoU (reg, final, closed solids): max difference "
          f"{fmt(max(drift) if drift else None, '{:.2e}')} over {len(drift)} parts", *notes]
    (args.out / "README.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nwrote {args.out / 'realcad_eval.csv'} and README.md")


if __name__ == "__main__":
    main()
