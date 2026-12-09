import cadquery as cq

# Overall dimensions
length = 28.6
width = 14.3
thickness = 3.2

# Pocket dimensions
pocket_radius = 5.35
pocket_depth = 2.0
pocket_spacing_x = length / 4.0  # Centers at -length/4 and +length/4

# Base rectangular plate
result = cq.Workplane("XY").box(length, width, thickness)

# Cut two circular flat-bottom pockets into the top face
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(-pocket_spacing_x, 0), (pocket_spacing_x, 0)])
    .circle(pocket_radius)
    .cutBlind(-pocket_depth)
)
