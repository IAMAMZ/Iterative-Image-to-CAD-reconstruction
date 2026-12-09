import cadquery as cq

# Main rectangular plate/swatch
length = 30.2
width = 19.0
height = 3.2

result = cq.Workplane("XY").box(length, width, height)
