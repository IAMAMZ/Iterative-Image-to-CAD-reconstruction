import cadquery as cq
import math

# Main dimensions
od = 62.0
id_ = 37.0
h = 22.0
hole_d = 5.0
hole_z = h / 2.0

# Base collar ring
result = (
    cq.Workplane("XY")
    .circle(od / 2.0)
    .circle(id_ / 2.0)
    .extrude(h)
)

# Two radial set-screw holes at 45 and 135 degrees
for angle in [45.0, 135.0]:
    hole = (
        cq.Workplane("YZ", origin=(0, 0, hole_z))
        .circle(hole_d / 2.0)
        .extrude(od)
        .rotate((0, 0, 0), (0, 0, 1), angle)
    )
    result = result.cut(hole)
