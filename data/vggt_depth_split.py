"""GT-pose split with VGGT depth: test50_gt95 (GT-fit cameras, SAM masks) with each photo's
depth replaced by VGGT's own, raw (data/realcad/test50/images/<id>/depth.npz, object units of
VGGT's frame, kept inside the SAM mask). No GT depth.

    python data/vggt_depth_split.py                        # all parts of test50_gt95
    python data/vggt_depth_split.py --ids 00015400 00050635
    python data/realcad_targets.py --split data/realcad/test50_gt95_vggtdepth

The depth stays on VGGT's scale (about 0.5-1.3x the cameras' scale on test50_gt95, inside the
[0.25, 4] gain range of refine.py --depth-align scale_shift), as MapAnything's is put on the
cameras' scale by hull_scale_depth.py. Photos where VGGT has no depth (it dropped some views,
e.g. 3 of 4 for 00103629) keep no depth: the gate uses their silhouettes only.
"""
import argparse
import shutil
from pathlib import Path

RC = Path(__file__).resolve().parent / "realcad"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", type=Path, default=RC / "test50_gt95", help="GT-pose split")
    ap.add_argument("--depth-from", type=Path, default=RC / "test50", help="split with VGGT depth")
    ap.add_argument("--out", type=Path, default=RC / "test50_gt95_vggtdepth")
    ap.add_argument("--ids", nargs="*", default=None)
    args = ap.parse_args()
    lines = [l.strip() for l in (args.src / "ids.txt").read_text().splitlines() if l.strip()]
    ids = args.ids or [l.split("/")[-1] for l in lines]
    for sub in ("images", "meshes", "poses"):
        (args.out / sub).mkdir(parents=True, exist_ok=True)
    for p in ids:
        dst = args.out / "images" / p
        dst.mkdir(exist_ok=True)
        for sub in ("rgb", "mask"):
            if (dst / sub).exists():
                shutil.rmtree(dst / sub)
            shutil.copytree(args.src / "images" / p / sub, dst / sub)
        shutil.copy2(args.depth_from / "images" / p / "depth.npz", dst / "depth.npz")
        for f in list((args.src / "meshes").glob(f"{p}.*")) + [args.src / "poses" / f"{p}.json"]:
            shutil.copy2(f, args.out / f.parent.name / f.name)
        print(f"{p}: ok", flush=True)
    have = {d.name for d in (args.out / "images").iterdir() if d.is_dir()}
    (args.out / "ids.txt").write_text("\n".join(l for l in lines if l.split("/")[-1] in have) + "\n")


if __name__ == "__main__":
    main()
