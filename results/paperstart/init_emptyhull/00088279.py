import cadquery as cq
import math

# Main block dimensions
length = 101.0
width = 37.0
height = 36.0

# Central hole and hex pocket parameters
hex_across_flats = 19.0
hex_diam = hex_across_flats / math.cos(math.radians(30))
hex_depth = 12.0
recess_diam = 23.0
recess_depth = 1.5
hole_diam = 11.0

# Build the block aligned with XY axes
part = (
    cq.Workplane("XY")
    .box(length, width, height)
    .edges("|Z")
    .fillet(2.0)
    # Shallow circular recess around the hex pocket
    .faces(">Z")
    .workplane()
    .circle(recess_diam / 2.0)
    .cutBlind(-recess_depth)
    # Hexagonal nut pocket
    .faces(">Z")
    .workplane()
    .polygon(6, hex_diam)
    .cutBlind(-hex_depth)
    # Through-hole for bolt
    .faces(">Z")
    .workplane()
    .circle(hole_diam / 2.0)
    .cutThruAll()
)

# Rotate to match the orientation in the reference photos (-45 degrees around Z)
result = part.rotate((0, 0, 0), (0, 0, 1), -45)
