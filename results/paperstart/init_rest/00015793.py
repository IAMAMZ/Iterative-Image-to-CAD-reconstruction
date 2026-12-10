import cadquery as cq

# Main dimensions of the hollow cylinder (ring)
r_outer = 75.0
r_inner = 53.0
height = 60.0

# Create the hollow cylindrical ring
result = (
    cq.Workplane("XY")
    .circle(r_outer)
    .circle(r_inner)
    .extrude(height)
)
