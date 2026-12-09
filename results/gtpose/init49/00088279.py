import cadquery as cq
import math

# Main dimensions
length = 26.0
width = 11.0
height = 6.0
corner_radius = 1.0

# Nut pocket and through-hole dimensions
nut_flat_to_flat = 6.2
nut_diameter = nut_flat_to_flat / math.cos(math.radians(30))
nut_depth = 3.0
hole_diameter = 3.4

# Build part
result = (
    cq.Workplane("XY")
    .box(length, width, height)
    .edges("|Z")
    .fillet(corner_radius)
    .faces(">Z")
    .workplane()
    .polygon(6, nut_diameter)
    .cutBlind(-nut_depth)
    .faces(">Z")
    .workplane()
    .hole(hole_diameter)
)
