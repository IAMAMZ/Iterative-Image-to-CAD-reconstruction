import cadquery as cq

# A thick-walled cylindrical ring / spacer
od = 31.0
id = 18.0
height = 11.0

result = (
    cq.Workplane("XY")
    .circle(od / 2.0)
    .circle(id / 2.0)
    .extrude(height)
)
