import cadquery as cq

radius = 15.0
length = 60.0

result = (
    cq.Workplane("XZ", origin=(0, -length / 2, 0))
    .circle(radius)
    .extrude(-length)
)
