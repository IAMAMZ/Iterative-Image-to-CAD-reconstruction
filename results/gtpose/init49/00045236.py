import cadquery as cq

length = 510.0
width = 42.0
height = 130.0

result = (
    cq.Workplane("XY")
    .box(length, width, height, centered=(True, True, False))
    .edges("|Z")
    .fillet(4.0)
    .edges(">Z")
    .fillet(6.0)
)
