import cadquery as cq

# Main dimensions
length = 140.0
width = 70.0
height = 15.0

# Pocket dimensions
pocket_diameter = 50.0
pocket_depth = 5.0
pocket_center_y = length / 4.0  # 35.0, centered in each half

# Create the base block and cut two circular blind pockets
result = (
    cq.Workplane("XY")
    .box(width, length, height)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, -pocket_center_y), (0, pocket_center_y)])
    .circle(pocket_diameter / 2.0)
    .cutBlind(-pocket_depth)
)
