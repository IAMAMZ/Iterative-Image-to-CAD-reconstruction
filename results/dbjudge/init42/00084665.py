import cadquery as cq

# Overall dimensions
base_x = 52.0
base_y = 111.0
base_height = 15.0

boss_x = 38.0
boss_y = 38.0
boss_height = 14.0

# Base rectangular slab with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(base_x, base_y, base_height)
    .edges("|Z")
    .fillet(2.5)
)

# Central square boss on top of the base with rounded vertical corners
boss = (
    cq.Workplane("XY")
    .workplane(offset=base_height / 2.0)
    .rect(boss_x, boss_y)
    .extrude(boss_height)
    .edges("|Z")
    .fillet(3.5)
)

result = base.union(boss)
