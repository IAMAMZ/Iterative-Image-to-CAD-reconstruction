import cadquery as cq

# Rectangular block with nominal dimensions 50 x 40 x 40
result = cq.Workplane("XY").box(50.0, 40.0, 40.0)
