# Depth chamfer judge (one-sided, many angles) on the pair benchmark

Depth chamfer judge (user's idea): per photo, the masked depth lifted into 3D (camera frame, that view's intrinsics only; as data/depth_box.target_sizes), the program placed on those points by a search over many rotations (24 cube rotations, each refined by rigid ICP), the lowest distance kept. No cameras, no rendering.

  half     one-sided chamfer: photo points -> program surface (the photo sees only part of the object, so the            program is not charged for what the photo cannot see). Trimmed mean (90 %) / program's longest side.   visible  half + the other direction for the program surface that FACES the camera at that pose            (back-face test; self-occlusion ignored): program-visible points -> photo points.   part2/3  user's idea: half + the other direction for the program's CLOSEST 1/2 (or 1/3) of its surface points            (a photo shows roughly that share of the surface): no visibility test; a too-big or too-thick program            is charged because its closest share spreads beyond the photo's points. Scale: VGGT depth has no scale, and with a free scale the one-sided distance prefers a too-big program (a big enough box contains the visible corner of any part), so each view's points are scaled so their fitted box's longest side equals the program's. Score = minus the mean over views (higher = better).

Share of decisive pairs (|aln gap| > 0.02) ordered right, mean over parts.

| parts | depth box | relief | chamfer, one-sided | + facing half | + closest 1/2 | + closest 1/3 |
|---|---|---|---|---|---|---|
| 8 loop parts | 81.4% | 61.0% | 59.0% | 59.3% | 59.6% | 60.6% |
| 42 one-shot-only parts | 71.6% | 58.2% | 44.6% | 45.1% | 43.4% | 44.9% |

## 8 loop parts, by the pair's lower box score

| lower box score | pairs | depth box | relief | chamfer, one-sided | + facing half | + closest 1/2 | + closest 1/3 |
|---|---|---|---|---|---|---|---|
| 0.00-0.60 | 2832 | 93% | 68% | 82% | 80% | 81% | 82% |
| 0.60-0.70 | 1275 | 89% | 59% | 56% | 56% | 54% | 55% |
| 0.70-0.80 | 1188 | 81% | 54% | 46% | 44% | 40% | 42% |
| 0.80-0.85 | 593 | 81% | 49% | 49% | 53% | 58% | 56% |
| 0.85-0.90 | 714 | 63% | 64% | 34% | 37% | 38% | 39% |
| 0.90-0.95 | 609 | 54% | 58% | 45% | 47% | 50% | 51% |
| 0.95-1.00 | 82 | 65% | 62% | 55% | 61% | 56% | 56% |

## Is the true shape ranked first? (share of the part's programs it beats)

| parts | depth box | chamfer, one-sided | + facing half | + closest 1/2 | + closest 1/3 |
|---|---|---|---|---|---|
| 8 loop parts | 78% | 64% | 62% | 65% | 63% |
| all parts | 72% | 63% | 54% | 53% | 58% |
