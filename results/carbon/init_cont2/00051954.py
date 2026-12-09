import cadquery as cq

# Dimensions
d_base = 45.0
h_base = 10.5
d_stem = 23.5
h_stem = 22.5

result = (
    cq.Workplane("XY")
    .circle(d_base / 2.0)
    .extrude(h_base)
    .faces(">Z")
    .workplane()
    .circle(d_stem / 2.0)
    .extrude(h_stem)
)
