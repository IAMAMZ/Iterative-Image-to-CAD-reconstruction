import cadquery as cq
import math

# Dimensions based on 3-inch (78mm) roller/wheel with 1/2" hex bore
diameter = 78.0
thickness = 40.0
chamfer_size = 3.0

# 1/2" hex shaft bore (with clearance, ~13.5mm across flats)
hex_across_flats = 13.5
hex_diameter = hex_across_flats / math.cos(math.radians(30))

# Build cylindrical wheel centered at origin with axis along X
wheel = (
    cq.Workplane("YZ")
    .circle(diameter / 2.0)
    .extrude(thickness, both=True)
    .chamfer(chamfer_size)
)

# Cut hexagonal through-hole oriented with horizontal flats
result = (
    wheel
    .workplane()
    .polygon(6, hex_diameter)
    .cutThruAll()
)
