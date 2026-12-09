import cadquery as cq
import math

# Dimensions based on photos and bounding box
arm_length = 37.0
arm_width = 17.5
thickness = 6.0
corner_radius = 2.5
top_fillet = 0.8

# 2D coordinates for symmetric 90-degree elbow / chevron
# Outer apex at (0, 0), arms extend at 45 degrees into +Y
sqrt2 = math.sqrt(2.0)
x1 = arm_length / sqrt2
y1 = arm_length / sqrt2

x2 = (arm_length - arm_width) / sqrt2
y2 = (arm_length + arm_width) / sqrt2

y3 = arm_width * sqrt2

pts = [
    (0.0, 0.0),
    (x1, y1),
    (x2, y2),
    (0.0, y3),
    (-x2, y2),
    (-x1, y1),
]

# Build main plate
result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(thickness)
    .edges("|Z")
    .fillet(corner_radius)
    .edges(">Z")
    .fillet(top_fillet)
)
