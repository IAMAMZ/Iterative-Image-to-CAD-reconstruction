import cadquery as cq

# Dimensions:
# Longest side (Y) = 172
# Width (X) = 110
# Height/Thickness (Z) = 15

result = cq.Workplane("XY").box(110, 172, 15)
