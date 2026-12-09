import cadquery as cq
import math

# Overall dimensions
length = 66.8
width = 26.0
height = 12.0
corner_radius = 2.0

# Central pocket and through-hole dimensions
hex_flat = 13.0  # distance across flats
pocket_depth = 5.5
hole_dia = 8.5

# Hexagon vertices oriented with flats parallel to Y axis (long axis)
# and vertices pointing along the Y axis
r = hex_flat / math.sqrt(3)
pts = [
    (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    for a in [30, 90, 150, 210, 270, 330]
]

# Base block with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(width, length, height)
    .edges("|Z")
    .fillet(corner_radius)
)

# Central through-hole
cutter_hole = (
    cq.Workplane("XY")
    .circle(hole_dia / 2.0)
    .extrude(height * 2, both=True)
)

# Hexagonal nut pocket on the top face
cutter_hex = (
    cq.Workplane("XY", origin=(0, 0, height / 2.0 - pocket_depth))
    .polyline(pts)
    .close()
    .extrude(pocket_depth + 1.0)
)

result = base.cut(cutter_hole).cut(cutter_hex)
