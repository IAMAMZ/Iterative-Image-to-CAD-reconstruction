import cadquery as cq

# Dimensions estimated from photos and silhouette bounds
outer_diameter = 95.7
inner_diameter = 67.5
height = 80.0

result = (
    cq.Workplane("XY")
    .circle(outer_diameter / 2)
    .circle(inner_diameter / 2)
    .extrude(height)
)
