import math
import cadquery as cq

r = 44.0
h = 46.0
d_hole = 26.0

# 6 vertices of the regular hexagon
pts = [
    (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    for a in range(0, 360, 60)
]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(h)
    .faces(">Z")
    .hole(d_hole)
)
