import cadquery as cq
import math

# Dimensions estimated from photos and visual hull bounds
OD = 36.0       # Outer diameter
ID = 24.0       # Inner bore diameter
H = 16.0        # Cylinder height
hole_dia = 4.0  # Radial set screw / pin hole diameter
hole_z = H / 2.0  # Centered along height
hole_angle = 135.0  # Oriented towards (-X, +Y)

# Main ring body
result = (
    cq.Workplane("XY")
    .circle(OD / 2.0)
    .circle(ID / 2.0)
    .extrude(H)
)

# Radial through-hole in the wall at 135 degrees
hole = (
    cq.Workplane("YZ", origin=(0, 0, hole_z))
    .circle(hole_dia / 2.0)
    .extrude(OD)
    .rotate((0, 0, 0), (0, 0, 1), hole_angle)
)

result = result.cut(hole)
