import cadquery as cq

# The target part is a cube rotated 45 degrees around Z so its corners align with the viewing axes
size = 60.0

result = (
    cq.Workplane("XY")
    .box(size, size, size)
    .rotate((0, 0, 0), (0, 0, 1), 45)
)
