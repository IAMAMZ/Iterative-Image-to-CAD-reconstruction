"""aln on the CAD solids instead of the triangle meshes.

aln (camfit_rescore.true_aln) aligns the program's mesh to the GT mesh (realcad_eval.align: similarity ICP on
surface samples) and takes the 3D IoU by mesh booleans, which need closed meshes: an exported mesh with a few open
seam edges or zero-volume slivers scores 0 even when the CAD solid is fine. Here the alignment is the same, but the
IoU is computed by OpenCASCADE on the solids:
    pred = the program's solid.step (the solid generate_solid.py exported), moved by the alignment
    gt   = data/realcad/test50/meshes/<part>.step (same frame and volume as the GT .stl)
    IoU  = vol(pred ∩ gt) / (vol(pred) + vol(gt) - vol(pred ∩ gt))
0 only if the program's solid is not a valid solid with volume (the rule check_solid applies when building it).

    from cad_iou import aln_cad; aln_cad("runs/.../solid.stl", "00015400") -> {"aln_cad", "aln_mesh", ...}
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "data"))
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

import realcad_eval as rce  # noqa: E402

GT = ROOT / "data" / "realcad" / "test50" / "meshes"


@lru_cache(maxsize=8)
def _gt(part):
    import cadquery as cq
    return cq.importers.importStep(str(GT / f"{part}.step")).val(), rce.gt_cad(part, rce.RC / "test50")


def _moved(shape, M):
    """shape moved by the 4x4 similarity M (uniform scale x rotation + translation)"""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    import cadquery as cq
    A = M[:3, :3]
    s = np.cbrt(np.linalg.det(A))
    if not s > 0:
        raise ValueError("alignment is not a proper similarity")
    T = gp_Trsf()
    R = A / s
    T.SetValues(*R[0], M[0, 3], *R[1], M[1, 3], *R[2], M[2, 3])   # rotation + translation
    S = gp_Trsf()
    S.SetScale(__import__("OCP.gp", fromlist=["gp_Pnt"]).gp_Pnt(0, 0, 0), float(s))
    T.Multiply(S)                                                  # x -> R (s x) + t
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, T, True).Shape())


def aln_cad(stl, part, mesh_too=False):
    """-> dict: aln_cad (CAD IoU after the mesh alignment), status, and aln_mesh (the old score) if mesh_too"""
    stl = Path(stl)
    mesh = trimesh.load(stl, force="mesh")
    return {"part": part, "path": str(stl), **aln_cad_mesh(mesh, stl.with_name("solid.step"), part, mesh_too)}


def aln_cad_mesh(mesh, step, part, mesh_too=False):
    """aln_cad for a loaded program mesh and its solid's STEP file (the same solid, in the mesh's frame)"""
    import cadquery as cq
    out = {}
    gsolid, gmesh = _gt(part)
    try:
        pred = cq.importers.importStep(str(step)).val()
    except Exception as e:                       # noqa: BLE001
        return {"aln_cad": 0.0, "status": f"no solid.step ({type(e).__name__})"}
    vp = pred.Volume() if pred.Solids() else 0.0
    if not pred.Solids() or not pred.isValid() or vp <= 1e-9 * pred.BoundingBox().DiagonalLength ** 3:
        return {"aln_cad": 0.0, "status": "not a valid solid"}
    M, info = rce.align(mesh, gmesh)
    if mesh_too:
        out["aln_mesh"] = float(rce.iou(gmesh, mesh.copy().apply_transform(M)) or 0.0) \
            if mesh.is_watertight and gmesh.is_watertight else 0.0
    moved = _moved(pred, M)
    vp, vg = moved.Volume(), gsolid.Volume()
    try:
        inter = moved.intersect(gsolid)
        vi = inter.Volume() if inter.Solids() else 0.0
    except Exception as e:                       # noqa: BLE001
        return {**out, "aln_cad": None, "status": f"boolean failed ({type(e).__name__})"}
    return {**out, "aln_cad": float(vi / (vp + vg - vi)), "status": "ok", "aln_scale": info["aln_scale"]}
