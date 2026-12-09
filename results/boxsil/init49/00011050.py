import cadquery as cq
import math

# Overall dimensions
width = 42.0
length = 59.2
thickness = 2.8

# Hole parameters
hole_spacing = 41.0
hole_d = 3.4

# Round counterbore at -Y
cb_d = 6.5
cb_depth = 1.6

# Hex nut pocket at +Y
hex_af = 5.8
hex_d = hex_af / math.cos(math.radians(30))
hex_depth = 1.8

# Build part directly on workplane
result = (
    cq.Workplane("XY")
    .box(width, length, thickness)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, -hole_spacing / 2.0)])
    .cboreHole(hole_d, cb_d, cb_depth)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, hole_spacing / 2.0)])
    .hole(hole_d)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, hole_spacing / 2.0)])
    .polygon(6, hex_d)
    .cutBlind(-hex_depth)
)
