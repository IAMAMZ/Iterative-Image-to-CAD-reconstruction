import cadquery as cq

# Dimensions matching bounding box: 78.1 x 80.6 x 104.6
# Cube / tower on the +X side, ramp on the -X side extending forward in +Y
cube_x = 45.0
ramp_x = 33.1  # 45.0 + 33.1 = 78.1
cube_y = 46.0
ramp_y = 80.6
total_z = 104.6
ramp_h_back = 40.0
ramp_h_front = 3.0

# 1. Main upright tower / cube
cube = (
    cq.Workplane("XY")
    .box(cube_x, cube_y, total_z, centered=(False, False, False))
)

# 2. Wedge / ramp attached along the -X face of the cube
# Slopes from the back (Y=0, Z=40) down to the front (Y=80.6, Z=3)
ramp = (
    cq.Workplane("YZ")
    .polyline([(0, 0), (ramp_y, 0), (ramp_y, ramp_h_front), (0, ramp_h_back)])
    .close()
    .extrude(-ramp_x)
)

# Combine into a single solid
part = cube.union(ramp)

# Fillet top edges of the tower
result = part.edges(">Z").fillet(1.5)
