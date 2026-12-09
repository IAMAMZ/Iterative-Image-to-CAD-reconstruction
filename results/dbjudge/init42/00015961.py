import cadquery as cq

# The part is a simple solid cylinder oriented along the X axis.
# Dimensions: diameter = 25 units, length = 50 units, centered at the origin.
radius = 12.5
half_length = 25.0

result = cq.Workplane("YZ").circle(radius).extrude(half_length, both=True)
