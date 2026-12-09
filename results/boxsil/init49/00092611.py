import cadquery as cq

# Dimensions of the flat rectangular card / plate
length = 60.0
width = 35.0
thickness = 2.0

result = cq.Workplane("XY").box(length, width, thickness)
