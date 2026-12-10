import math
import cadquery as cq

# Dimensions
R = 36.0          # circumradius of hexagon (corner-to-corner diameter = 72.0)
H = 36.0          # height of prism
hole_dia = 18.0   # central hole diameter

# Hexagon vertices oriented with flat faces facing +X and -X
pts = [
    (R * math.cos(math.radians(30 + 60 * i)), R * math.sin(math.radians(30 + 60 * i)))
    for i in range(6)
]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(H)
    .faces(">Z")
    .workplane()
    .hole(hole_dia)
)
