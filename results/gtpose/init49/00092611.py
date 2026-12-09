import cadquery as cq

# Overall dimensions
length = 69.8  # along Y
width = 40.0   # along X
height = 2.0   # along Z

# Rim / recess dimensions
rim_width = 2.0
recess_depth = 0.8

# Create the flat rectangular plate with a raised perimeter rim
result = (
    cq.Workplane("XY")
    .box(width, length, height)
    .faces(">Z")
    .workplane()
    .rect(width - 2 * rim_width, length - 2 * rim_width)
    .cutBlind(-recess_depth)
)
