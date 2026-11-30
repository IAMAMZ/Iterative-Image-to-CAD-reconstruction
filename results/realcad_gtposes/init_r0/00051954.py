import cadquery as cq

# Base cylinder and central boss
base_diameter = 12.0
base_height = 2.0
boss_diameter = 7.0
boss_height = 6.0

result = (
    cq.Workplane("XY")
    .circle(base_diameter / 2)
    .extrude(base_height)
    .faces(">Z")
    .circle(boss_diameter / 2)
    .extrude(boss_height)
)
