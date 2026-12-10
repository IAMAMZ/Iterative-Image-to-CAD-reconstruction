import cadquery as cq

# Dimensions
length = 200.0  # along Y
width = 90.0  # along X
height = 18.0  # along Z

pocket_diameter = 70.0
pocket_depth = 12.0
pocket_spacing = 90.0  # center-to-center along Y

# Base block with two circular pockets
result = (
    cq.Workplane("XY")
    .box(width, length, height)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, -pocket_spacing / 2), (0, pocket_spacing / 2)])
    .circle(pocket_diameter / 2)
    .cutBlind(-pocket_depth)
)
