import cadquery as cq

length = 28.7
width = 14.0
height = 3.8

pocket_radius = 5.0
pocket_depth = 2.2
pocket_offset_x = 7.0

result = (
    cq.Workplane("XY")
    .box(length, width, height)
    .faces(">Z")
    .workplane()
    .pushPoints([(-pocket_offset_x, 0), (pocket_offset_x, 0)])
    .circle(pocket_radius)
    .cutBlind(-pocket_depth)
)
