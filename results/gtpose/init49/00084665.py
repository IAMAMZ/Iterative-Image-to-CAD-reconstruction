import cadquery as cq

# Base dimensions
base_l = 1320.0
base_w = 660.0
base_h = 150.0
base_r = 45.0

# Raised boss dimensions
boss_l = 600.0
boss_w = 420.0
boss_h = 145.0
boss_r = 35.0

# Base plate with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(base_l, base_w, base_h)
    .edges("|Z")
    .fillet(base_r)
)

# Central raised boss with rounded vertical corners
boss = (
    cq.Workplane("XY", origin=(0, 0, base_h / 2.0 + boss_h / 2.0))
    .box(boss_l, boss_w, boss_h)
    .edges("|Z")
    .fillet(boss_r)
)

# Combine into single solid
result = base.union(boss)
