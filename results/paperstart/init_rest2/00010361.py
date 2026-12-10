import cadquery as cq
import math

# Overall dimensions based on visual hull bounding box (49.1 x 31.5 x 55.4)
total_w = 31.5
half_w = total_w / 2.0

# 2D profile points in XZ plane
# Upright leans back by ~5.5 degrees from vertical
theta = math.radians(5.5)
tan_t = math.tan(theta)

# Extrude main L-bracket body symmetrically along Y
profile = (
    cq.Workplane("XZ")
    .moveTo(-44.1, 0)
    .lineTo(0.3, 0)
    .threePointArc((2.7, 2.4), (1.627, 4.4))
    .lineTo(0.089, 4.4)
    .lineTo(5.0, 55.4)
    .lineTo(1.2, 55.4)
    .lineTo(-3.769, 3.8)
    .lineTo(-44.1, 3.8)
    .close()
)

result = profile.extrude(half_w, both=True)

# Fillet outer corners
# Front vertical corners of base
result = result.edges(cq.selectors.NearestToPointSelector((-44.1, 15.75, 1.9))).fillet(3.0)
result = result.edges(cq.selectors.NearestToPointSelector((-44.1, -15.75, 1.9))).fillet(3.0)

# Top outer corners of upright
result = result.edges(cq.selectors.NearestToPointSelector((3.1, 15.75, 55.4))).fillet(3.0)
result = result.edges(cq.selectors.NearestToPointSelector((3.1, -15.75, 55.4))).fillet(3.0)

# Base pocket
pocket_base = (
    cq.Workplane("XY", origin=(-23.8, 0, 3.8))
    .rect(35.6, 27.1)
    .extrude(-2.2)
)
pocket_base = pocket_base.edges("|Z").fillet(1.5)
result = result.cut(pocket_base)

# Upright pocket
pocket_up = (
    cq.Workplane("XY")
    .box(10.0, 27.1, 46.0)
    .edges("|Z")
    .fillet(1.5)
    .rotate((0, 0, 0), (0, 1, 0), -5.5)
    .translate((-4.08, 0, 29.5))
)
result = result.cut(pocket_up)

# Hinge pin hole
hinge_hole = (
    cq.Workplane("XZ", origin=(0.3, 0, 2.4))
    .circle(1.0)
    .extrude(total_w, both=True)
)
result = result.cut(hinge_hole)

# Grip ribs along top edge
for y in [-11.0, -8.8, -6.6, -4.4, -2.2, 0.0, 2.2, 4.4, 6.6, 8.8, 11.0]:
    rib_cut = (
        cq.Workplane("YZ", origin=(0, y, 55.4))
        .circle(0.45)
        .extrude(10.0, both=True)
    )
    result = result.cut(rib_cut)
