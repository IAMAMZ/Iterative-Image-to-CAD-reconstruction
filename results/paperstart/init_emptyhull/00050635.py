import cadquery as cq

# Main rectangular block based on measured dimensions
length = 92.1
width = 67.0
height = 16.2

result = cq.Workplane("XY").box(length, width, height)
