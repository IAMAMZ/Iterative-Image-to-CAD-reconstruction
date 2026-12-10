import cadquery as cq

# Dimensions estimated from photos and visual hull bounds:
# Length (Y) ~ 80, Width (X) ~ 42, Height (Z) ~ 32
lid_length = 80.0
lid_width = 42.0
lid_height = 12.0

base_length = 77.0
base_width = 39.0
base_height = 20.0

corner_radius = 2.0
edge_fillet = 1.0

# Base section (lower body)
base = (
    cq.Workplane("XY")
    .box(base_width, base_length, base_height, centered=(True, True, False))
    .edges("|Z")
    .fillet(corner_radius)
    .edges("<Z")
    .fillet(edge_fillet)
)

# Lid section (upper body, slightly overlapping base for a clean boolean union)
lid = (
    cq.Workplane("XY", origin=(0, 0, base_height - 0.5))
    .box(lid_width, lid_length, lid_height + 0.5, centered=(True, True, False))
    .edges("|Z")
    .fillet(corner_radius)
    .edges(">Z")
    .fillet(edge_fillet)
)

result = base.union(lid)
