import cadquery as cq

# Approximate dimensions derived from photos and calibrated bounding box
length = 160.0
width = 8.5
height = 35.0

# Angle in XY plane matching the calibrated camera views
angle = 148.3

result = (
    cq.Workplane("XY")
    .box(length, width, height)
    .edges("|Z")
    .fillet(1.5)
    .edges(">Z")
    .fillet(0.8)
    .rotate((0, 0, 0), (0, 0, 1), angle)
)
