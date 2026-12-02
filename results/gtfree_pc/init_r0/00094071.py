import math
import cadquery as cq

# Hexagonal prism with through hole
# Circumscribed radius (vertex-to-center distance)
R = 36.5
height = 42.0
hole_diameter = 21.0

# Define hexagon vertices starting at angle 0 (+X axis)
pts = [
    (R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
    for a in range(0, 360, 60)
]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(height)
    .faces(">Z")
    .hole(hole_diameter)
)
