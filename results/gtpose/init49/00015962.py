import cadquery as cq

# Dimensions
length = 274.0
width = 140.0
thickness = 18.0

# Hole diameter and position
hole_diameter = 50.0
# Equal margins of 45 units on left (-X), front (-Y), and back (+Y)
hole_x = -length / 2.0 + width / 2.0

result = (
    cq.Workplane("XY")
    .box(length, width, thickness)
    .faces(">Z")
    .workplane()
    .moveTo(hole_x, 0)
    .circle(hole_diameter / 2.0)
    .cutThruAll()
)
