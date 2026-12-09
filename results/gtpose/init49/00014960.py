import cadquery as cq

# Dimensions of the rectangular prism block
width = 76.0
depth = 76.0
height = 166.0
fillet_radius = 3.5

# Create the filleted block and rotate 45 degrees around Z to match camera orientations
result = (
    cq.Workplane("XY")
    .box(width, depth, height)
    .edges()
    .fillet(fillet_radius)
    .rotate((0, 0, 0), (0, 0, 1), 45)
)
