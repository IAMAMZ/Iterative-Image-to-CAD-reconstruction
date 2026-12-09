import cadquery as cq

# Standard test specimen bar
# Dimensions: thickness (X) = 4.0, length (Y) = 50.0, height (Z) = 10.0
result = cq.Workplane("XY").box(4.0, 50.0, 10.0)
