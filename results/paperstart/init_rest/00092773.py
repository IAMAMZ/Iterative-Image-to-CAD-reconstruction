import cadquery as cq

# Rectangular plate with rounded corners
length = 120.0
width = 96.0
thickness = 4.0
corner_radius = 8.0

result = (
    cq.Workplane("XY")
    .rect(length, width)
    .extrude(thickness)
    .edges("|Z")
    .fillet(corner_radius)
)
