"""Geometric checker: how close is a candidate part to a target part, view by view?

Both parts must be rendered with the same rig AND in the same frame, otherwise a
part twice the size would look identical. Render the candidate with --like:

    uv run python generate_solid.py target.py    --out runs/_scratch/target
    uv run python generate_solid.py candidate.py --out runs/_scratch/cand --like runs/_scratch/target
    uv run python compare.py runs/_scratch/target runs/_scratch/cand   # -> .../cand/diff/

Per view it measures
  * silhouette IoU   = |target AND candidate| / |target OR candidate|   (1 = same outline)
  * depth error      = |depth_cand - depth_target| on pixels both cover, as mean (MAE),
                       RMSE and 95th percentile, in normalised units and in mm (shown to the agent)
  * depth_err        = the score's depth term, over the UNION of both silhouettes:
                       min(|depth error|, DEPTH_CAP) where both cover, DEPTH_CAP where only one
                       does. Always defined, and shrinking the overlap cannot lower it (the
                       MAE on the overlap alone can be gamed that way, and is undefined when
                       the outlines don't overlap).
and writes, per view,
  * <view>_overlay.png  grey = both, RED = missing material (in target, not candidate),
                        BLUE = extra material (in candidate, not target)
  * <view>_depth_signed.png  outline + SIGNED depth error in one image (refine.py
                        --residual-view signed): grey background, light red/blue = missing/extra,
                        white = right depth, orange = candidate surface behind the target's,
                        purple = in front, full colour at +-SIGNED_VMAX
  * <view>_depth_err.png heatmap of the depth error where both cover (pale = 0,
                        dark = >= --depth-vmax), uncovered pixels shown like the overlay
plus summary.png (all views side by side) and report.json.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import layout

BG = (255, 255, 255)
BOTH = (200, 200, 200)
MISSING = (215, 38, 38)     # red: target has material here, candidate doesn't
EXTRA = (38, 98, 215)       # blue: candidate has material here, target doesn't

DEPTH_CAP = 0.1   # normalised units (unit bounding sphere): ~5% of the part's size
# "shift": compare RELATIVE depth: per view, the median of (candidate - target) over the pixels
# both have depth is removed first, for target depth whose absolute distance is unreliable (a
# predicted depth map, e.g. MapAnything). "scale_shift": also a per-view depth scale (the target
# is fitted to the candidate as gain * target + shift, robust least squares), for predicted depth
# whose relief is stretched too (scale-and-shift invariant, as in monocular depth evaluation).
# refine.py --depth-align sets it.
DEPTH_ALIGN = "none"

# pale yellow -> orange -> red -> dark purple   (low error -> high error)
_STOPS = np.array([[255, 247, 188], [254, 196, 79], [236, 112, 20], [189, 0, 38], [84, 0, 60]],
                  dtype=np.float64)


def colormap(t):
    """t in [0, 1] (any shape) -> uint8 RGB."""
    t = np.clip(t, 0, 1) * (len(_STOPS) - 1)
    i = np.minimum(t.astype(int), len(_STOPS) - 2)
    f = (t - i)[..., None]
    return (_STOPS[i] * (1 - f) + _STOPS[i + 1] * f).round().astype(np.uint8)


# ------------------------------------------------------------------ metrics
def depth_alignment(mask_t, depth_t, mask_c, depth_c, align=None):
    """-> (gain, shift): the target's depth is compared as gain * target + shift.
    none: (1, 0); shift: (1, median of candidate - target); scale_shift: robust least-squares
    fit of the candidate's depth by gain * target + shift, over the pixels both have depth."""
    align = align or DEPTH_ALIGN
    if align == "none":
        return 1.0, 0.0
    known = mask_t & mask_c & (depth_t > 0) & (depth_c > 0)
    if known.sum() < 10:
        return 1.0, 0.0
    t, c = depth_t[known].astype(np.float64), depth_c[known].astype(np.float64)
    if align == "shift":
        return 1.0, float(np.median(c - t))
    A = np.stack([t, np.ones_like(t)], 1)
    g, s = np.linalg.lstsq(A, c, rcond=None)[0]
    for _ in range(3):                                 # drop the worst residuals, refit
        r = np.abs(c - g * t - s)
        keep = r <= max(3 * np.median(r), 1e-6)
        if keep.sum() < 10:
            break
        g, s = np.linalg.lstsq(A[keep], c[keep], rcond=None)[0]
    # degenerate: fall back to the shift. Both depths are in the same frame's units, so g is
    # near 1; g -> 0 would let a flat candidate "explain" any target relief (zero error)
    if not np.isfinite(g) or not 0.25 <= g <= 4.0:
        return 1.0, float(np.median(c - t))
    return float(g), float(s)


def depth_shift(mask_t, depth_t, mask_c, depth_c, align=None) -> float:
    """The constant removed by --depth-align shift (0 for none)."""
    return depth_alignment(mask_t, depth_t, mask_c, depth_c,
                           "shift" if (align or DEPTH_ALIGN) == "shift" else "none")[1]


def view_metrics(mask_t, depth_t, mask_c, depth_c, mm_per_unit=1.0, shift=0.0, gain=1.0):
    """All the numbers for one view. Masks are bool, depths float (0 = background).
    The target's depth is compared as gain * target + shift (depth_alignment)."""
    inter = mask_t & mask_c
    union = mask_t | mask_c
    m = {
        "iou": float(inter.sum() / union.sum()) if union.any() else 1.0,
        "missing_px": int((mask_t & ~mask_c).sum()),
        "extra_px": int((mask_c & ~mask_t).sum()),
        "target_px": int(mask_t.sum()),
        "candidate_px": int(mask_c.sum()),
    }
    # photo targets (mask_source png): the target depth may be unknown (0) inside its mask;
    # such pixels count for the silhouette but are left out of every depth number
    known = inter & (depth_t > 0) & (depth_c > 0)
    n_union, n_inter, n_known = int(union.sum()), int(inter.sum()), int(known.sum())
    if n_known:
        err = np.abs(depth_c[known] - shift - gain * depth_t[known]).astype(np.float64)
        capped = float(np.minimum(err, DEPTH_CAP).sum())
    else:
        capped = 0.0
    # union-based, capped: a pixel only one shape covers counts as a full DEPTH_CAP error
    n_scored = n_union - (n_inter - n_known)
    m["depth_err"] = (capped + DEPTH_CAP * (n_union - n_inter)) / n_scored if n_scored else 0.0
    if n_known:
        m.update(depth_mae=float(err.mean()), depth_rmse=float(np.sqrt((err ** 2).mean())),
                 depth_p95=float(np.percentile(err, 95)))
    else:  # nothing in common: depth error is undefined
        m.update(depth_mae=None, depth_rmse=None, depth_p95=None)
    for k in ("depth_mae", "depth_rmse", "depth_p95"):
        m[k + "_mm"] = None if m[k] is None else m[k] * mm_per_unit
    m["depth_shift"], m["depth_gain"] = shift, gain
    return m


def largest_residual(mask_t, mask_c, min_px=20):
    """Biggest connected blob of missing or extra material in one view.
    -> (area_px, (row0, row1, col0, col1)) or (0, None)."""
    from scipy import ndimage
    lab, n = ndimage.label(mask_t ^ mask_c)
    if n == 0:
        return 0, None
    areas = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    k = int(np.argmax(areas))
    if areas[k] < min_px:
        return 0, None
    sl = ndimage.find_objects(lab)[k]
    return int(areas[k]), (sl[0].start, sl[0].stop, sl[1].start, sl[1].stop)


# ------------------------------------------------------------------ images
def overlay_image(mask_t, mask_c):
    img = np.empty(mask_t.shape + (3,), np.uint8)
    img[:] = BG
    img[mask_t & mask_c] = BOTH
    img[mask_t & ~mask_c] = MISSING
    img[mask_c & ~mask_t] = EXTRA
    return img


FIXED = (30, 160, 60)       # edit-effect image: wrong before the edit, right after
BROKE = (215, 38, 38)       # right before the edit, wrong after
STILL_WRONG = (245, 222, 190)


def edit_effect_image(mask_t, mask_cur, mask_new):
    """What an edit changed, relative to the state it was made from (FEEDBACK_PLAN 3.2):
    green = pixels it fixed, red = pixels it broke, grey = part pixels right before and
    after, faint = wrong before and after, white = background before and after.
    -> (rgb image, {"fixed": px, "broke": px})"""
    ok_cur, ok_new = mask_t == mask_cur, mask_t == mask_new
    img = np.empty(mask_t.shape + (3,), np.uint8)
    img[:] = BG
    img[ok_cur & ok_new & mask_t] = BOTH
    img[~ok_cur & ~ok_new] = STILL_WRONG
    fixed, broke = ~ok_cur & ok_new, ok_cur & ~ok_new
    img[fixed] = FIXED
    img[broke] = BROKE
    return img, {"fixed": int(fixed.sum()), "broke": int(broke.sum())}


def write_effect_images(target_dir: Path, cur_dir: Path, new_dir: Path, out: Path, views=None):
    """<out>/<view>_effect.png for every (or the given) view. -> {view: counts}"""
    tv, _ = load_views(target_dir)
    cv, _ = load_views(cur_dir)
    nv, _ = load_views(new_dir)
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    for v in (views or tv):
        img, counts[v] = edit_effect_image(tv[v][0], cv[v][0], nv[v][0])
        Image.fromarray(img).save(out / f"{v}_effect.png")
    (out / "effect.json").write_text(json.dumps(counts))
    return counts


# signed depth error (--residual-view signed): one image with outline AND depth, and the
# direction of every depth error. Grey background so "correct" (white) reads as part.
SIGNED_BG = (150, 150, 150)
SIGNED_UNKNOWN = (105, 105, 105)    # both cover the pixel, target depth unknown (photo targets)
SIGNED_MISSING = (234, 135, 135)    # light red: target only
SIGNED_EXTRA = (136, 168, 233)      # light blue: candidate only
SIGNED_VMAX = DEPTH_CAP             # normalised units at full colour (~5% of the part's size)
# white -> orange: candidate surface BEHIND the target's (material missing in front)
_BEHIND = np.array([[255, 255, 255], [254, 224, 182], [253, 184, 99], [224, 130, 20],
                    [179, 88, 6], [127, 59, 8]], dtype=np.float64)
# white -> purple: candidate surface IN FRONT of the target's (extra material in front)
_IN_FRONT = np.array([[255, 255, 255], [216, 218, 235], [178, 171, 210], [128, 115, 172],
                      [84, 39, 136], [45, 0, 75]], dtype=np.float64)


def _ramp(stops, t):
    t = np.clip(t, 0, 1) * (len(stops) - 1)
    i = np.minimum(t.astype(int), len(stops) - 2)
    f = (t - i)[..., None]
    return (stops[i] * (1 - f) + stops[i + 1] * f).round().astype(np.uint8)


def signed_colormap(e, vmax):
    """Signed depth error (candidate - target, along the view axis) -> uint8 RGB:
    white = 0, orange = candidate behind the target surface, purple = in front."""
    e = np.asarray(e, dtype=np.float64)
    out = np.empty(e.shape + (3,), np.uint8)
    behind = e >= 0
    out[behind] = _ramp(_BEHIND, e[behind] / vmax)
    out[~behind] = _ramp(_IN_FRONT, -e[~behind] / vmax)
    return out


def signed_depth_image(mask_t, depth_t, mask_c, depth_c, vmax=SIGNED_VMAX, shift=0.0, gain=1.0):
    """Outline and signed depth error in one image: grey background, light red = target
    only, light blue = candidate only, and where both cover the pixel the signed depth error
    (white = right depth, orange = candidate surface behind the target's, purple = in front)."""
    img = np.empty(mask_t.shape + (3,), np.uint8)
    img[:] = SIGNED_BG
    img[mask_t & mask_c] = SIGNED_UNKNOWN
    img[mask_t & ~mask_c] = SIGNED_MISSING
    img[mask_c & ~mask_t] = SIGNED_EXTRA
    known = mask_t & mask_c & (depth_t > 0) & (depth_c > 0)
    img[known] = signed_colormap(depth_c[known].astype(np.float64) - shift
                                 - gain * depth_t[known], vmax)
    return img


def depth_error_image(mask_t, depth_t, mask_c, depth_c, vmax, shift=0.0, gain=1.0):
    img = overlay_image(mask_t, mask_c)
    # dim the red/blue so the heatmap is what stands out
    for sel, col in ((mask_t & ~mask_c, MISSING), (mask_c & ~mask_t, EXTRA)):
        img[sel] = (np.array(col) * 0.35 + np.array(BG) * 0.65).astype(np.uint8)
    inter = mask_t & mask_c & (depth_t > 0) & (depth_c > 0)
    img[inter] = colormap(np.abs(depth_c[inter] - shift - gain * depth_t[inter]) / vmax)
    return img


def _label(img, lines):
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        d.text((6, 5 + 12 * i), line, fill=(0, 0, 0))
    return im


def _legend(width, vmax, mm_per_unit):
    h = 40
    im = Image.new("RGB", (width, h), BG)
    d = ImageDraw.Draw(im)
    x = 6
    for col, txt in ((BOTH, "both"), (MISSING, "missing (target only)"), (EXTRA, "extra (candidate only)")):
        d.rectangle([x, 6, x + 12, 18], fill=col)
        d.text((x + 16, 6), txt, fill=(0, 0, 0))
        x += 22 + 7 * len(txt)
    bar_x, bar_w = x + 10, 160
    if bar_x + bar_w + 120 < width:
        ramp = colormap(np.linspace(0, 1, bar_w))[None].repeat(12, 0)
        im.paste(Image.fromarray(ramp), (bar_x, 6))
        d.text((bar_x - 2, 22), "0", fill=(0, 0, 0))
        d.text((bar_x + bar_w - 60, 22), f">= {vmax * mm_per_unit:.2f} mm", fill=(0, 0, 0))
        d.text((bar_x + bar_w + 8, 6), "depth error", fill=(0, 0, 0))
    return im


# ------------------------------------------------------------------ io
def load_views(run_dir: Path):
    """-> ({view: (mask, depth)}, info) from a generate_solid.py output directory.
    The silhouette is where the depth map is set, unless info.json has
    "mask_source": "png" (photo targets, data/realcad_targets.py): then it is
    renders/<view>_mask.png and the depth may cover only part of it."""
    info = json.loads(layout.info(run_dir).read_text())
    depth = np.load(layout.depth(run_dir))
    if info.get("mask_source") == "png":
        views = {v: (np.asarray(Image.open(layout.render(run_dir, v, "_mask")).convert("L")) > 127,
                     depth[v]) for v in info["views"]}
    else:
        views = {v: (depth[v] > 0, depth[v]) for v in info["views"]}
    return views, info


def compare(target_dir: Path, cand_dir: Path, out: Path, depth_vmax=0.05, thumb=256,
            depth_align=None):
    """depth_align: "none", "shift" or "scale_shift" (see DEPTH_ALIGN, the default)."""
    depth_align = depth_align or DEPTH_ALIGN
    tv, tinfo = load_views(target_dir)
    cv, cinfo = load_views(cand_dir)
    if tinfo["normalization"] != cinfo["normalization"]:
        print("warning: target and candidate were rendered in different frames; render the "
              "candidate with `generate_solid.py ... --like <target dir>` for a fair comparison",
              file=sys.stderr)
    missing = set(tv) - set(cv)
    if missing:
        raise ValueError(f"candidate has no renders for views {sorted(missing)}")
    mm = 1.0 / tinfo["normalization"]["scale"]   # normalised units -> target's mm
    out.mkdir(parents=True, exist_ok=True)

    per_view, tiles = {}, []
    for v, (mt, dt) in tv.items():
        mc, dc = cv[v]
        g, sh = depth_alignment(mt, dt, mc, dc, depth_align)
        m = view_metrics(mt, dt, mc, dc, mm, sh, g)
        per_view[v] = m
        ov = overlay_image(mt, mc)
        de = depth_error_image(mt, dt, mc, dc, depth_vmax, sh, g)
        Image.fromarray(ov).save(out / f"{v}_overlay.png")
        Image.fromarray(de).save(out / f"{v}_depth_err.png")
        Image.fromarray(signed_depth_image(mt, dt, mc, dc, shift=sh, gain=g)).save(
            out / f"{v}_depth_signed.png")
        dtxt = "depth n/a" if m["depth_mae"] is None else f"depth MAE {m['depth_mae_mm']:.2f} mm"
        small = lambda a: np.asarray(Image.fromarray(a).resize((thumb, thumb), Image.NEAREST))
        tiles.append((_label(small(ov), [v, f"IoU {m['iou']:.3f}"]), _label(small(de), [v, dtxt])))

    depths = [m["depth_mae"] for m in per_view.values() if m["depth_mae"] is not None]
    worst = min(per_view, key=lambda v: per_view[v]["iou"])
    report = {
        "target": str(target_dir), "candidate": str(cand_dir),
        "mean_iou": float(np.mean([m["iou"] for m in per_view.values()])),
        "min_iou": per_view[worst]["iou"], "worst_view": worst,
        "mean_depth_mae": float(np.mean(depths)) if depths else None,
        "mean_depth_mae_mm": float(np.mean(depths)) * mm if depths else None,
        "mean_depth_err": float(np.mean([m["depth_err"] for m in per_view.values()])),
        "mm_per_unit": mm, "depth_vmax": depth_vmax, "signed_vmax": SIGNED_VMAX,
        "depth_align": depth_align,
        "views": per_view,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")

    # summary sheet: row 1 = overlays, row 2 = depth heatmaps, legend underneath
    n = len(tiles)
    legend = _legend(n * thumb, depth_vmax, mm)
    sheet = Image.new("RGB", (n * thumb, 2 * thumb + legend.height), BG)
    for i, (ov, de) in enumerate(tiles):
        sheet.paste(ov, (i * thumb, 0))
        sheet.paste(de, (i * thumb, thumb))
    sheet.paste(legend, (0, 2 * thumb))
    sheet.save(out / "summary.png")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", type=Path, help="generate_solid.py output dir of the target")
    ap.add_argument("candidate", type=Path, help="... of the candidate (rendered with --like target)")
    ap.add_argument("--out", type=Path, default=None, help="default: <candidate>/diff")
    ap.add_argument("--depth-vmax", type=float, default=0.05,
                    help="depth error (normalised units) shown as the darkest colour")
    args = ap.parse_args()
    r = compare(args.target, args.candidate, args.out or args.candidate / layout.DIFF, args.depth_vmax)
    print(f"{'view':10s} {'IoU':>6s} {'missing':>8s} {'extra':>7s} {'depth MAE mm':>13s}")
    for v, m in r["views"].items():
        d = "n/a" if m["depth_mae_mm"] is None else f"{m['depth_mae_mm']:.3f}"
        print(f"{v:10s} {m['iou']:6.3f} {m['missing_px']:8d} {m['extra_px']:7d} {d:>13s}")
    d = "n/a" if r["mean_depth_mae_mm"] is None else f"{r['mean_depth_mae_mm']:.3f} mm"
    print(f"mean IoU {r['mean_iou']:.3f} (worst: {r['worst_view']} {r['min_iou']:.3f}), "
          f"mean depth MAE {d}")


if __name__ == "__main__":
    main()
