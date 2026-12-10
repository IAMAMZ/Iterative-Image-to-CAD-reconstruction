import cadquery as cq

# The target part is a 3D-printed rectangular block (cuboid).
# Analysis of silhouettes and camera geometries gives dimensions:
# X = 50, Y = 30, Z = 40.
result = cq.Workplane("XY").box(50, 30, 40)
