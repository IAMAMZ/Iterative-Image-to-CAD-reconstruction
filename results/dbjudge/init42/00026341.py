import cadquery as cq

# Main rectangular bar dimensions
length = 74.3
width = 19.0
thickness = 8.0

# Build the bar with rounded vertical corners and filleted top/bottom edges
result = (
    cq.Workplane("XY")
    .box(width, length, thickness)
    .edges("|Z")
    .fillet(2.5)
    .faces("|Z")
    .edges()
    .fillet(1.0)
)
