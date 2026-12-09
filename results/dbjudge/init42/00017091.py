import cadquery as cq

# Overall dimensions
length_x = 55.0
depth_y = 35.0
base_height = 10.0
total_height = 29.0

# Wall dimensions
wall_thickness = 9.0
wall_vertical_height = 5.0
chamfer_size = total_height - (base_height + wall_vertical_height)  # 14.0 mm

# Bottom channel dimensions
channel_height = 3.5
back_foot_width = 8.0
front_foot_width = 6.0

# 1. Base plate
base = cq.Workplane("XY").box(
    length_x, depth_y, base_height, centered=(True, True, False)
)

# 2. Bottom channel running through along X
channel_y_width = depth_y - back_foot_width - front_foot_width
channel_y_center = -depth_y / 2.0 + back_foot_width + channel_y_width / 2.0

channel = (
    cq.Workplane("XY")
    .box(length_x + 2.0, channel_y_width, channel_height, centered=(True, True, False))
    .translate((0, channel_y_center, 0))
)

base = base.cut(channel)

# 3. Upright wall at the back (-Y side)
wall_height = total_height - base_height
wall = (
    cq.Workplane("XY")
    .box(length_x, wall_thickness, wall_height, centered=(True, True, False))
    .translate((0, -depth_y / 2.0 + wall_thickness / 2.0, base_height))
)

# 4. 45-degree chamfers on the left and right top ends of the wall
wall = wall.edges("|Y and >Z").chamfer(chamfer_size)

# Combine into final solid
result = base.union(wall)
