import cadquery as cq

# Dimensions
d_base = 12.0
h_base = 2.5
d_cyl = 7.2
h_cyl = 6.0

# Model: circular base flange with a central cylindrical boss
result = (
    cq.Workplane("XY")
    .circle(d_base / 2.0)
    .extrude(h_base)
    .faces(">Z")
    .workplane()
    .circle(d_cyl / 2.0)
    .extrude(h_cyl)
)
