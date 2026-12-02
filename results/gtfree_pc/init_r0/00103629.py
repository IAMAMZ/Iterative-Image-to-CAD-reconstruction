import cadquery as cq
import math

# Overall dimensions
od = 89.5
id = 57.0
height = 39.2

# Hole parameters
hole_dia = 4.0
hole_z = 11.0
hole_angle = -45.0  # degrees around Z, visible on front-left face

# Base collar body
result = (
    cq.Workplane("XY")
    .circle(od / 2)
    .circle(id / 2)
    .extrude(height)
)

# Chamfers on top and bottom rims
result = result.edges(">Z").chamfer(1.0)
result = result.edges("<Z").chamfer(0.5)

# Radial set-screw hole through the wall
cutter = (
    cq.Workplane("YZ")
    .circle(hole_dia / 2)
    .extrude(od)
    .translate((0, 0, hole_z))
    .rotate((0, 0, 0), (0, 0, 1), hole_angle)
)

result = result.cut(cutter)
