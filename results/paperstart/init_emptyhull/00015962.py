import cadquery as cq

# Dimensions
length = 80.0
width = 40.0
thickness = 10.0
hole_diameter = 20.0
hole_y = -20.0

# Rectangular plate with circular through-hole
result = (
    cq.Workplane("XY")
    .box(width, length, thickness)
    .faces(">Z")
    .workplane()
    .moveTo(0, hole_y)
    .hole(hole_diameter)
)
