import cadquery as cq

# Dimensions
total_height = 43.3
outer_dia = 14.8
outer_radius = outer_dia / 2.0

top_chamfer = 0.8
bottom_chamfer = 0.5

groove_z = 7.5
groove_width = 1.4
groove_depth = 0.6
groove_radius = outer_radius - groove_depth

# Hexagonal hole dimensions (corner-to-corner circumscribed diameter)
hex_dia = 8.0

# Base cylinder
result = (
    cq.Workplane("XY")
    .circle(outer_radius)
    .extrude(total_height)
)

# Outer chamfers on top and bottom
result = (
    result
    .faces(">Z").edges()
    .chamfer(top_chamfer)
    .faces("<Z").edges()
    .chamfer(bottom_chamfer)
)

# Circumferential groove near the base
groove_cutter = (
    cq.Workplane("XY", origin=(0, 0, groove_z - groove_width / 2.0))
    .circle(outer_radius + 1.0)
    .circle(groove_radius)
    .extrude(groove_width)
)
result = result.cut(groove_cutter)

# Hexagonal through-hole
hex_cutter = (
    cq.Workplane("XY", origin=(0, 0, -1))
    .polygon(6, hex_dia)
    .extrude(total_height + 2)
)
result = result.cut(hex_cutter)
