"""Turn MapAnything output (data/notebooks/mapanything_kaggle.ipynb) into a RealCAD split whose depth.npz is
MapAnything's, with everything else (photos, masks, cameras, GT mesh) copied from the source split.

    python data/mapanything_import.py runs/_kaggle/mapanything_out.zip --variant full
    python data/realcad_targets.py --split data/realcad/test50_gt95_mapanything_full

MapAnything returns its points in its own frame (the first camera's) and at its own scale, even
when it is given the cameras. They are moved onto ours by the similarity that maps its 4 output
cameras onto the 4 given ones (rotation from the per-view rotations, scale and shift from the
camera centres; realcad_targets.camera_similarity), so only the cameras are used.
For every photo pixel inside the SAM mask: look up that world point at the matching pixel of the
model's resolution (through K and the output intrinsics), move it into the split's normalised
frame (p_n = (p - centre) * scale) and take its z along our own camera. So the depth is measured in exactly the cameras the checker renders with,
whatever resolution the model ran at. GT depth is read only to print a diagnostic.
"""
import argparse
import io
import json
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "data"))
from mapanything_bundle import cams_metric          # noqa: E402
from realcad_targets import camera_similarity       # noqa: E402


def view_depth(pts, valid, K_out, K, c2w_gl, centre, scale, mask):
    """pts (h, w, 3) metres, valid (h, w) -> depth (H, W) in normalised units, 0 outside."""
    H, W = mask.shape
    h, w = valid.shape
    r, c = np.nonzero(mask)
    u = (c + 0.5 - K[0, 2]) * K_out[0, 0] / K[0, 0] + K_out[0, 2] - 0.5
    v = (r + 0.5 - K[1, 2]) * K_out[1, 1] / K[1, 1] + K_out[1, 2] - 0.5
    ui, vi = np.rint(u).astype(int), np.rint(v).astype(int)
    ok = (ui >= 0) & (ui < w) & (vi >= 0) & (vi < h)
    ok[ok] = valid[vi[ok], ui[ok]]
    p = (pts[vi[ok], ui[ok]].astype(np.float64) - centre) * scale
    pc = (p - c2w_gl[:3, 3]) @ c2w_gl[:3, :3]               # OpenGL camera: looks along -z
    d = np.zeros((H, W), np.float32)
    d[r[ok], c[ok]] = np.maximum(-pc[:, 2], 0)
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zip", type=Path, help="mapanything_out.zip from the notebook")
    ap.add_argument("--variant", default="full", help="full or masked (notebook VARIANTS)")
    ap.add_argument("--split", type=Path, default=ROOT / "data" / "realcad" / "test50_gt95")
    ap.add_argument("--out", type=Path, default=None,
                    help="default data/realcad/<split>_mapanything_<variant>")
    ap.add_argument("--min-conf", type=float, default=0.0, help="drop points below this confidence")
    args = ap.parse_args()
    out = args.out or args.split.parent / f"{args.split.name}_mapanything_{args.variant}"
    z = zipfile.ZipFile(args.zip)
    meta = json.loads(z.read("meta.json")) if "meta.json" in z.namelist() else {}
    names = sorted(n for n in z.namelist() if n.startswith(f"{args.variant}/") and n.endswith(".npz"))
    if not names:
        raise SystemExit(f"no {args.variant}/*.npz in {args.zip}")
    for sub in ("poses", "meshes", "images"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    ids = []
    for n in names:
        part = Path(n).stem
        res = np.load(io.BytesIO(z.read(n)))
        pose = json.loads((args.split / "poses" / f"{part}.json").read_text())
        centre, scale = np.asarray(pose["centre"], float), float(pose["scale"])
        src = args.split / "images" / part
        gt = np.load(src / "depth.npz")                     # diagnostic only
        given = {k: {"c2w": v["c2w_cv_m"]} for k, v in cams_metric(pose)["views"].items()}
        outc = {k: {"c2w": res[f"{k}/camera_poses"]} for k in given}
        s, R, t, align = camera_similarity(outc, given)     # x_given = s R x_out + t
        print(part, f"MapAnything -> given cameras: scale {s:.3f}, centre rms "
              f"{align['centre_rms'] * 1000:.1f} mm, rotation err {align['rot_err_deg']} deg")
        depth, diag = {}, {}
        for k, v in pose["views"].items():
            mask = np.asarray(Image.open(src / "mask" / f"{k}.png").convert("L")) > 127
            valid = res[f"{k}/mask"].reshape(res[f"{k}/mask"].shape[:2]) > 0.5
            if args.min_conf and f"{k}/conf" in res.files:
                valid &= res[f"{k}/conf"] >= args.min_conf
            pts = s * res[f"{k}/pts3d"].astype(np.float64) @ R.T + t
            d = view_depth(pts, valid, res[f"{k}/intrinsics"], np.asarray(v["K"], float),
                           np.asarray(v["c2w"], float), centre, scale, mask)
            depth[k] = d
            mm = (d > 0) & (gt[k] > 0)
            e = d[mm] - gt[k][mm]
            diag[k] = {"coverage": round(float((d > 0).sum() / max(mask.sum(), 1)), 3),
                       "mae_vs_gt": round(float(np.abs(e).mean()), 4) if mm.any() else None,
                       "bias_vs_gt": round(float(e.mean()), 4) if mm.any() else None}
            diag[k]["camera_similarity"] = {"scale": round(s, 4),
                                             "centre_rms_mm": round(align["centre_rms"] * 1000, 2)}
        print(part, diag)
        pose = dict(pose)
        pose["source"] = (f"masks: SAM 3; cameras: as {args.split.name}; depth: MapAnything "
                          f"({meta.get('model', '?')}, variant {args.variant}) given these cameras "
                          f"(metric) and the photos; no GT depth")
        pose["mapanything_depth"] = diag
        (out / "poses" / f"{part}.json").write_text(json.dumps(pose, indent=1))
        shutil.copy(args.split / "meshes" / f"{part}.stl", out / "meshes" / f"{part}.stl")
        dst = out / "images" / part
        for sub in ("rgb", "mask"):
            shutil.copytree(src / sub, dst / sub, dirs_exist_ok=True)
        np.savez_compressed(dst / "depth.npz", **depth)
        ids.append(part)
    # "<group>/<id>" lines as in the source split (realcad_eval.py finds the CAD json through
    # them), merged with the parts already in `out`, so a second batch adds to the split
    have = {d.name for d in (out / "images").iterdir() if d.is_dir()}
    lines = [l.strip() for l in (args.split / "ids.txt").read_text().splitlines() if l.strip()]
    (out / "ids.txt").write_text("\n".join(l for l in lines if l.split("/")[-1] in have) + "\n")
    print(f"{len(ids)} parts -> {out} ({len(have)} in the split)")


if __name__ == "__main__":
    main()
