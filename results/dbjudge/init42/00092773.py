import cadquery as cq

# Dimensions
length = 95.0
width = 60.0
thickness = 3.0
fillet_radius = 3.0

# Create the rectangular plate with rounded vertical corners, oriented at 45 degrees
result = (
    cq.Workplane("XY")
    .rect(length, width)
    .extrude(thickness)
    .edges("|Z")
    .fillet(fillet_radius)
    .rotate((0, 0, 0), (0, 0, 1), 45)
)
