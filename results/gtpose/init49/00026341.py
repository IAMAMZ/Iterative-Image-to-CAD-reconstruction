import cadquery as cq

length = 317.0
width = 80.0
height = 35.0
corner_radius = 12.0
top_fillet = 4.0

result = (
    cq.Workplane("XY")
    .box(length, width, height)
    .edges("|Z")
    .fillet(corner_radius)
    .faces(">Z")
    .edges()
    .fillet(top_fillet)
)
