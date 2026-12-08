import cadquery as cq

# DIN 705 collar dimensions
od = 36.0
id_ = 24.0
height = 14.0
hole_dia = 5.0

# Base ring centered at Z=0
collar = (
    cq.Workplane("XY")
    .circle(od / 2.0)
    .circle(id_ / 2.0)
    .extrude(height)
    .translate((0, 0, -height / 2.0))
)

# Radial set screw hole through one wall
hole = (
    cq.Workplane("YZ", origin=(-od / 2.0 - 2.0, 0, 0))
    .circle(hole_dia / 2.0)
    .extrude(od / 2.0 - id_ / 2.0 + 4.0)
)

# Cut hole and rotate to 225 degrees (-X, -Y direction)
result = collar.cut(hole).rotate((0, 0, 0), (0, 0, 1), 45)
