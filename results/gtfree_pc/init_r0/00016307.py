import cadquery as cq

# Dimensions
length = 117.0
width = 58.5
height = 14.0
hole_dia = 44.0
hole_depth = 10.0

# Base block with two circular blind pockets
result = (
    cq.Workplane("XY")
    .box(width, length, height, centered=(True, True, False))
    .faces(">Z")
    .workplane()
    .pushPoints([(0, -length / 4), (0, length / 4)])
    .circle(hole_dia / 2.0)
    .cutBlind(-hole_depth)
)
