import cadquery as cq

# Dimensions based on photos and bounding box (approx 81.9 x 80.6 x 93.2)
cube_w = 45.0      # Cube width in X
cube_l = 45.0      # Cube length in Y
cube_h = 92.0      # Cube height in Z

ramp_w = 36.0      # Shelf/ramp width in X
shelf_l = 45.0     # Shelf length in Y (coplanar with cube)
ramp_l = 36.0      # Ramp sloping length in Y
shelf_h = 36.0     # Shelf height in Z

# Create the tall cube at X in [0, cube_w], Y in [0, cube_l], Z in [0, cube_h]
cube = (
    cq.Workplane("XY")
    .box(cube_w, cube_l, cube_h, centered=False)
)

# Create the shelf and ramp section at X in [-ramp_w, 0]
# Profile in the YZ plane:
# - Starts at Y = 0, Z = 0
# - Goes up to Z = shelf_h at Y = 0
# - Horizontal shelf to Y = shelf_l, Z = shelf_h
# - Slopes down to Z = 0 at Y = shelf_l + ramp_l
# - Closes along the bottom back to Y = 0, Z = 0
ramp_pts = [
    (0.0, 0.0),
    (0.0, shelf_h),
    (shelf_l, shelf_h),
    (shelf_l + ramp_l, 0.0),
]

ramp_section = (
    cq.Workplane("YZ")
    .polyline(ramp_pts)
    .close()
    .extrude(-ramp_w)  # Extrudes along -X
)

# Combine both solids
result = cube.union(ramp_section)
