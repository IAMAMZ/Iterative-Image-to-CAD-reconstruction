import cadquery as cq

# Dimensions
total_length = 79.6
total_width = 42.0
total_height = 30.0
base_height = 13.5
lid_height = total_height - base_height

wall_step = 1.0
base_length = total_length - 2 * wall_step
base_width = total_width - 2 * wall_step

lid_corner_r = 3.5
base_corner_r = 2.5
top_edge_r = 1.0

# Base (lower section)
base = (
    cq.Workplane("XY")
    .rect(base_length, base_width)
    .extrude(base_height)
    .edges("|Z")
    .fillet(base_corner_r)
)

# Lid (upper section with slight overhang)
lid = (
    cq.Workplane("XY", origin=(0, 0, base_height))
    .rect(total_length, total_width)
    .extrude(lid_height)
    .edges("|Z")
    .fillet(lid_corner_r)
)

# Combine parts
result = base.union(lid)

# Fillet top perimeter edge
result = result.edges(">Z").fillet(top_edge_r)
