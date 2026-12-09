import cadquery as cq

# Hollow cylinder / sleeve
outer_diameter = 15.6
inner_diameter = 11.0
height = 19.4

result = (
    cq.Workplane("XY")
    .circle(outer_diameter / 2.0)
    .circle(inner_diameter / 2.0)
    .extrude(height)
)
