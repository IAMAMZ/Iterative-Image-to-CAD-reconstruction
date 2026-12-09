import cadquery as cq

# Dimensions
d_base = 45.4
h_base = 17.0
d_stem = 27.5
h_stem = 54.8

result = (
    cq.Workplane("XY")
    .circle(d_base / 2.0)
    .extrude(h_base)
    .faces(">Z")
    .workplane()
    .circle(d_stem / 2.0)
    .extrude(h_stem)
)
