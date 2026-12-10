import cadquery as cq

# Cylinder with length 200 and diameter 100 (radius 50)
# Oriented along the diagonal X=Y in the XY plane to match camera views
result = (
    cq.Workplane("XY")
    .cylinder(200, 50)
    .rotate((0, 0, 0), (0, 1, 0), 90)
    .rotate((0, 0, 0), (0, 0, 1), 45)
)
