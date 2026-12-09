"""Picture of the cross-view consistency check (data/pose_consistency.py) on one part and one view pair.

View A's masked pixels are lifted to 3D with A's depth and camera, then projected into view B with B's camera:
  green  = inside B's mask and not in front of B's surface (consistent)
  red    = outside B's mask (silhouette error)
  orange = inside the mask but in front of B's own depth (free-space error: B would see through it)
Three camera sets: GT-fit (reference), VGGT's raw cameras, and the consistency pick (test50_v2_pc).

    python results/pose_consistency/example.py [part] [A] [B]   -> results/pose_consistency/example_<part>.png
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data"))
import pose_consistency as pc  # noqa: E402

part = sys.argv[1] if len(sys.argv) > 1 else "00014960"
RC = ROOT / "data" / "realcad"
views = pc.load_views(part, "test50_v2")
keys = list(views)
if len(sys.argv) > 3:
    A, B = sys.argv[2], sys.argv[3]
else:   # the pair where VGGT's cameras contradict each other most
    vc = pc.cams_of(json.loads((RC / "test50_v2" / "poses" / f"{part}.json").read_text()), keys)
    s0 = pc.score(views, vc)["scale"]
    A, B = max(((a, b) for a in keys for b in keys if a != b and a in vc and b in vc),
               key=lambda ab: sum(pc._pair(pc._lift(views[ab[0]], *vc[ab[0]], s0), views[ab[1]], *vc[ab[1]], s0)))
sets = {"GT-fit cameras": RC / "test50_gt" / "poses" / f"{part}.json",
        "VGGT's cameras": RC / "test50_v2" / "poses" / f"{part}.json",
        "consistency-picked cameras": RC / "test50_v2_pc" / "poses" / f"{part}.json"}

fig, ax = plt.subplots(1, 3, figsize=(15, 5.4))
photo = np.array(Image.open(RC / "test50_v2" / "images" / part / "rgb" / f"{B}.jpg").convert("RGB"))
H, W = views[B]["mask"].shape
if photo.shape[:2] != (H, W):
    photo = np.array(Image.fromarray(photo).resize((W, H)))
edge = views[B]["mask"] ^ ndimage.binary_erosion(views[B]["mask"], iterations=3)
for a, (name, f) in zip(ax, sets.items()):
    cams = pc.cams_of(json.loads(f.read_text()), keys)
    sc = pc.score(views, cams)
    s = sc["scale"]
    Xw = pc._lift(views[A], *cams[A], s)
    c2w, K = cams[B]
    Xb = (Xw - c2w[:3, 3]) @ c2w[:3, :3]
    z = -Xb[:, 2]
    zs = np.where(z > 1e-6, z, 1.0)
    u = K[0, 0] * Xb[:, 0] / zs + K[0, 2]
    w = -K[1, 1] * Xb[:, 1] / zs + K[1, 2]
    ui, wi = np.clip(np.round(u).astype(int), 0, W - 1), np.clip(np.round(w).astype(int), 0, H - 1)
    inb = (z > 1e-6) & (u >= 0) & (u < W) & (w >= 0) & (w < H)
    inside = inb & views[B]["mask"][wi, ui]
    Db = s * views[B]["D"][wi, ui]
    front = inside & (Db > 0) & (z < Db * (1 - pc.TAU))
    ok = inside & ~front
    img = photo.copy()
    img[edge] = (40, 120, 255)
    a.imshow(img)
    k = np.arange(len(u))[::3]
    for sel, col in ((ok, "#22c55e"), (front, "#f59e0b"), (~inside, "#ef4444")):
        kk = k[sel[k] & inb[k]] if col == "#ef4444" else k[sel[k]]
        a.scatter(u[kk], w[kk], s=1.5, c=col, linewidths=0)
    a.set_xlim(0, W); a.set_ylim(H, 0); a.axis("off")
    a.set_title(f"{name}\nview {A} -> view {B}: outside {1 - inside.mean():.0%}, in front {front.mean():.0%}\n"
                f"score over all pairs {sc['score']:.2f} (lower = more consistent)", fontsize=10)
fig.suptitle(f"Part {part}: view {A}'s points drawn on view {B}'s photo (blue = view {B}'s mask outline). "
             "\ngreen = consistent, red = outside the outline, orange = in front of view B's surface", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.9))
out = Path(__file__).parent / f"example_{part}.png"
fig.savefig(out, dpi=110)
print(out)
