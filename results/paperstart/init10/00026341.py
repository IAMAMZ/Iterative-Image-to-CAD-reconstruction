import cadquery as cq

# Rectangular bar with filleted vertical and top edges
# Longest dimension ~200 along Y, width along X, height along Z
width = 50.0
length = 200.0
height = 20.0

result = (
    cq.Workplane("XY")
    .box(width, length, height)
    .edges("|Z")
    .fillet(6.0)
    .edges(">Z")
    .fillet(3.0)
)
