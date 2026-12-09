"""Put a predicted-depth RealCAD split on the cameras' scale, using only the cameras and the
SAM masks (no GT depth): one factor per part = median over views of
median(visual-hull depth / predicted depth) over the pixels both cover.

    python data/hull_scale_depth.py --src data/realcad/test50_gt95_mapanything_masked \
        --targets data/generated/targets/realcad_test50_gt95_mapanything_masked \
        --out data/realcad/test50_gt95_mapanything_hullscaled --ids 00015400 ...

Why: refine.py --depth-align scale_shift fits gain * target + shift per view but only accepts a
gain in [0.25, 4] (compare.py), else it falls back to the shift alone. Raw MapAnything depth is
2-60x off the cameras' scale, so the gate compared a stretched relief. The hull is an outer
bound, so its front surface is a little nearer than the part: a small bias, absorbed by the
per-view fit.

Reads the built targets (rig cameras, masks, internal/depth.npz in normalised units) to measure
the factor, then writes a copy of the split with images/<id>/depth.npz multiplied by it
(normalised units in both, so one factor serves both). Logs the factor per part to
<out>/hull_scale.json.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import layout  # noqa: E402
from mask_fit import load_views  # noqa: E402
from rig import cam_K, load_rig_for  # noqa: E402


def hull_points(target: Path, rig: dict, n=160, extent=1.6):
    tviews, _ = load_views(target)
    g = np.linspace(-extent, extent, n)
    P = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    keep = np.ones(len(P), bool)
    for c in rig["cameras"]:
        if c["name"] not in tviews:
            continue
        mask = tviews[c["name"]][0]
        H, W = mask.shape
        K = np.asarray(cam_K(c, rig), float)
        T = np.asarray(c["pose_c2w"], float)
        pc = (P - T[:3, 3]) @ T[:3, :3]
        z = -pc[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            u = np.floor(K[0, 0] * pc[:, 0] / z + K[0, 2])
            r = np.floor(K[1, 2] - K[1, 1] * pc[:, 1] / z)
        ok = (z > 0) & (u >= 0) & (u < W) & (r >= 0) & (r < H)
        inside = np.zeros(len(P), bool)
        inside[ok] = mask[r[ok].astype(int), u[ok].astype(int)]
        keep &= inside
    return P[keep], tviews


def hull_depth(P, cam, K, shape):
    """Nearest hull voxel per pixel (z along the view axis); 0 where the hull does not project."""
    H, W = shape
    T = np.asarray(cam["pose_c2w"], float)
    pc = (P - T[:3, 3]) @ T[:3, :3]
    z = -pc[:, 2]
    u = np.floor(K[0, 0] * pc[:, 0] / z + K[0, 2]).astype(int)
    r = np.floor(K[1, 2] - K[1, 1] * pc[:, 1] / z).astype(int)
    ok = (z > 0) & (u >= 0) & (u < W) & (r >= 0) & (r < H)
    zb = np.full(H * W, np.inf)
    np.minimum.at(zb, r[ok] * W + u[ok], z[ok])
    zb[~np.isfinite(zb)] = 0.0
    return zb.reshape(H, W)


def part_scale(target: Path) -> dict:
    rig = load_rig_for(target)
    P, tviews = hull_points(target, rig)
    if not len(P):
        raise ValueError(f"{target.name}: empty visual hull")
    depth = np.load(layout.depth(target))
    per = {}
    for c in rig["cameras"]:
        n = c["name"]
        if n not in depth.files or n not in tviews:
            continue
        d = depth[n].astype(np.float64)
        hz = hull_depth(P, c, np.asarray(cam_K(c, rig), float), d.shape)
        m = (d > 0) & (hz > 0)
        if m.sum() > 50:
            per[n] = float(np.median(hz[m]) / np.median(d[m]))
    if not per:
        raise ValueError(f"{target.name}: no view with both hull and depth")
    return {"scale": float(np.median(list(per.values()))), "per_view": per, "hull_voxels": int(len(P))}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", type=Path, required=True, help="data/realcad/<split> with predicted depth")
    ap.add_argument("--targets", type=Path, required=True, help="its built targets dir")
    ap.add_argument("--out", type=Path, required=True, help="new data/realcad/<split> dir")
    ap.add_argument("--ids", nargs="+", required=True)
    ap.add_argument("--ids-from", type=Path, default=ROOT / "data" / "realcad" / "test50_gt" / "ids.txt",
                    help="ids.txt with <group>/<id> lines for these parts")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    log_f = args.out / "hull_scale.json"
    log = json.loads(log_f.read_text()) if log_f.exists() else {}      # add to an existing split
    for p in args.ids:
        s = part_scale(args.targets / p)
        log[p] = s
        dst = args.out / "images" / p
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(args.src / "images" / p, dst)
        d = np.load(args.src / "images" / p / "depth.npz")
        np.savez_compressed(dst / "depth.npz", **{k: (d[k] * s["scale"]).astype(d[k].dtype) for k in d.files})
        for sub, ext in (("meshes", ".stl"), ("meshes", ".step"), ("poses", ".json")):
            f = args.src / sub / f"{p}{ext}"
            if f.exists():
                (args.out / sub).mkdir(exist_ok=True)
                shutil.copy2(f, args.out / sub / f.name)
        print(f"{p}: depth x {s['scale']:.4f} (views {', '.join(f'{k} {v:.3f}' for k, v in s['per_view'].items())})",
              flush=True)
    # "<group>/<id>" lines (realcad_eval.py finds cad_json/<group>/<id>.json through them); the
    # MapAnything splits list bare ids, so take the lines of the GT-pose split
    ids = [l.strip() for l in args.ids_from.read_text().splitlines()
           if l.strip() and l.strip().split("/")[-1] in log]
    (args.out / "ids.txt").write_text("\n".join(ids) + "\n")
    log_f.write_text(json.dumps(dict(sorted(log.items())), indent=1))


if __name__ == "__main__":
    main()
