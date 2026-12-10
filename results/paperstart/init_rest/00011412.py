import cadquery as cq

# Overall dimensions
height = 50.0
outer_radius = 10.0
top_chamfer = 1.2
bottom_chamfer = 0.8

# Retention groove near bottom
groove_z = 8.0
groove_center_r = 10.4
groove_radius = 1.2

# Hexagonal socket hole
hex_diameter = 9.2
hex_depth = 38.0

# 1. Main cylindrical body
part = cq.Workplane("XY").circle(outer_radius).extrude(height)

# 2. Chamfer outer top and bottom edges
part = part.faces(">Z").edges().chamfer(top_chamfer)
part = part.faces("<Z").edges().chamfer(bottom_chamfer)

# 3. Circumferential detent groove near the base
groove = (
    cq.Workplane("XZ")
    .moveTo(groove_center_r, groove_z)
    .circle(groove_radius)
    .revolve(360, (0, 0, 0), (0, 1, 0))
)
part = part.cut(groove)

# 4. Hexagonal socket blind hole from the top
hex_cutter = (
    cq.Workplane("XY", origin=(0, 0, height))
    .polygon(6, hex_diameter)
    .extrude(-hex_depth)
)
part = part.cut(hex_cutter)

result = part
