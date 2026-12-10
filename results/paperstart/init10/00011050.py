import cadquery as cq

# Overall dimensions
length = 200.0  # Y axis
width = 150.0   # X axis
thickness = 7.0 # Z axis

rim_width = 8.0
recess_depth = 1.5
corner_radius = 6.0
inner_radius = 3.0

hole_y = 78.0
hole_d = 5.5
hex_d = 13.0
hex_depth = 3.0
cbore_d = 13.5
cbore_depth = 0.8

# Create main base plate
base = (
    cq.Workplane("XY")
    .box(width, length, thickness, centered=(True, True, False))
    .edges("|Z")
    .fillet(corner_radius)
    .faces(">Z")
    .chamfer(1.2)
)

# Recessed center pocket
pocket = (
    cq.Workplane("XY", origin=(0, 0, thickness - recess_depth))
    .box(width - 2 * rim_width, length - 2 * rim_width, recess_depth + 1.0, centered=(True, True, False))
    .edges("|Z")
    .fillet(inner_radius)
)
result = base.cut(pocket)

# Through holes
holes = (
    cq.Workplane("XY")
    .pushPoints([(0, hole_y), (0, -hole_y)])
    .circle(hole_d / 2)
    .extrude(thickness, combine=False)
)
result = result.cut(holes)

# Hexagonal nut pockets in the recessed floor
floor_z = thickness - recess_depth
hex_pockets = (
    cq.Workplane("XY", origin=(0, 0, floor_z - hex_depth))
    .pushPoints([(0, hole_y), (0, -hole_y)])
    .polygon(6, hex_d)
    .extrude(hex_depth + 0.1, combine=False)
)
result = result.cut(hex_pockets)

# Circular counterbore / lead-in at the top of the hex pockets
cbores = (
    cq.Workplane("XY", origin=(0, 0, floor_z - cbore_depth))
    .pushPoints([(0, hole_y), (0, -hole_y)])
    .circle(cbore_d / 2)
    .extrude(cbore_depth + 0.1, combine=False)
)
result = result.cut(cbores)
