import cadquery as cq

# Dimensions
total_width = 49.5   # X
total_depth = 30.0   # Y
base_height = 11.0   # Z to shelf
total_height = 32.5  # Z to top of upright wall

foot_width = 4.5
channel_height = 3.0
channel_width = total_width - 2 * foot_width

wall_width = 34.5
wall_x_min = -total_width / 2.0
wall_x_max = wall_x_min + wall_width

wall_y_back = total_depth / 2.0
wall_top_thick = 3.5
wall_bot_thick = 11.0

chamfer_size = 7.5

# 1. Base block
base = cq.Workplane("XY").box(
    total_width, total_depth, base_height, centered=(True, True, False)
)

# 2. Bottom channel along Y
channel = cq.Workplane("XY").box(
    channel_width, total_depth + 4.0, channel_height, centered=(True, True, False)
)
base = base.cut(channel)

# 3. Upright wall profile in YZ plane, extruded along X
# Vertices in (Y, Z): overlap slightly into base for a clean union
overlap = 1.0
pts = [
    (wall_y_back, base_height - overlap),
    (wall_y_back, total_height),
    (wall_y_back - wall_top_thick, total_height),
    (wall_y_back - wall_bot_thick, base_height),
    (wall_y_back - wall_bot_thick, base_height - overlap),
]

wall = (
    cq.Workplane("YZ", origin=(wall_x_min, 0, 0))
    .polyline(pts)
    .close()
    .extrude(wall_width)
)

# 4. Chamfer top corners of upright wall (cut at 45 deg in XZ)
# Left corner cut
cut_left_pts = [
    (wall_x_min - 1.0, total_height - chamfer_size),
    (wall_x_min - 1.0, total_height + 2.0),
    (wall_x_min + chamfer_size, total_height + 2.0),
]
cut_left = (
    cq.Workplane("XZ", origin=(0, 0, 0))
    .polyline(cut_left_pts)
    .close()
    .extrude(total_depth + 4.0, both=True)
)

# Right corner cut
cut_right_pts = [
    (wall_x_max + 1.0, total_height - chamfer_size),
    (wall_x_max + 1.0, total_height + 2.0),
    (wall_x_max - chamfer_size, total_height + 2.0),
]
cut_right = (
    cq.Workplane("XZ", origin=(0, 0, 0))
    .polyline(cut_right_pts)
    .close()
    .extrude(total_depth + 4.0, both=True)
)

wall = wall.cut(cut_left).cut(cut_right)

# Combine base and upright wall
result = base.union(wall)
