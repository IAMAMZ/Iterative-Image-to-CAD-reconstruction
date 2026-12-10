import cadquery as cq

# Dimensions
depth_x = 100.0    # Total depth of the base in X
length_y = 180.0   # Total length of the base in Y
base_h = 24.0      # Thickness of the base plate
total_h = 80.0     # Total height to top of wall

# 1. Base plate
base = cq.Workplane("XY").box(depth_x, length_y, base_h, centered=(True, True, False))

# 2. Bottom channel running along Y
slot_w_x = 66.0
slot_h_z = 5.0
base = (
    base.faces("<Z")
    .workplane()
    .rect(slot_w_x, length_y + 10.0)
    .cutBlind(slot_h_z)
)

# 3. Upright wall at the back (-X)
# Wall extends from Y = -90 to Y = +30 (length 120), leaving a 60mm shelf on the right (+Y)
wall_y_max = 30.0
wall_len_y = 120.0

wall = (
    cq.Workplane("XZ", origin=(0, wall_y_max, 0))
    .moveTo(-depth_x / 2.0, base_h)
    .lineTo(-depth_x / 2.0, total_h)
    .lineTo(-36.0, total_h)
    .lineTo(-14.0, 42.0)
    .lineTo(-14.0, base_h)
    .close()
    .extrude(wall_len_y)  # Extrudes towards -Y to reach Y = -90
)

result = base.union(wall)

# 4. Chamfers on the left and right ends of the upright wall
# Right end chamfer at Y = 30
cutter_right = (
    cq.Workplane("YZ", origin=(-depth_x / 2.0 - 5.0, 0, 0))
    .polyline([(-2.0, total_h), (30.0, 48.0), (35.0, 48.0), (35.0, total_h + 5.0), (-2.0, total_h + 5.0)])
    .close()
    .extrude(60.0)
)
result = result.cut(cutter_right)

# Left end chamfer at Y = -90
cutter_left = (
    cq.Workplane("YZ", origin=(-depth_x / 2.0 - 5.0, 0, 0))
    .polyline([(-58.0, total_h), (-90.0, 48.0), (-95.0, 48.0), (-95.0, total_h + 5.0), (-58.0, total_h + 5.0)])
    .close()
    .extrude(60.0)
)
result = result.cut(cutter_left)
