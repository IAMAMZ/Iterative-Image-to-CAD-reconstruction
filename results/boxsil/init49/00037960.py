import cadquery as cq

# Dimensions estimated from photos and visual hull bounds:
# Outer diameter ~90, inner diameter ~60, height ~80
outer_radius = 45.0
inner_radius = 30.0
height = 80.0

result = (
    cq.Workplane("XY")
    .circle(outer_radius)
    .circle(inner_radius)
    .extrude(height)
)
