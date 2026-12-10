import math
import cadquery as cq

# Dimensions based on measured bounding box (~88.8 x 89.9 x 39.2)
od = 89.35
id = 55.0
height = 39.2

# Radial hole dimensions
hole_diameter = 5.0
hole_z = 18.5
hole_angle = -37.5  # degrees, positioned at the front-left matching the photo

# Base ring body
result = (
    cq.Workplane("XY")
    .circle(od / 2.0)
    .circle(id / 2.0)
    .extrude(height)
)

# Radial set-screw hole through the wall
cutter = (
    cq.Workplane("YZ", origin=(0, 0, hole_z))
    .circle(hole_diameter / 2.0)
    .extrude(od)
    .rotate((0, 0, 0), (0, 0, 1), hole_angle)
)

result = result.cut(cutter)

# Chamfer the top rim edges
result = result.edges(">Z").chamfer(0.8)
