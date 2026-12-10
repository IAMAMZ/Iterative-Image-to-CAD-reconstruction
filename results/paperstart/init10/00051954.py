import cadquery as cq

base_diameter = 75.0
base_height = 13.0
cylinder_diameter = 45.0
cylinder_height = 47.0

result = (
    cq.Workplane("XY")
    .circle(base_diameter / 2.0)
    .extrude(base_height)
    .faces(">Z")
    .circle(cylinder_diameter / 2.0)
    .extrude(cylinder_height)
)
