import cadquery as cq

# Rectangular block with dimensions measured from calibrated depth maps
length = 92.1  # X dimension
width = 67.0   # Y dimension
height = 16.2  # Z dimension

result = cq.Workplane("XY").box(length, width, height)
