import cadquery as cq

# Dimensions based on calibrated bounding box: 86.4 x 78.9 x 95.2 (X x Y x Z)
# The part is a planar T-shaped bracket/stand with a stabilizing foot,
# extruded to thickness 16 and oriented at ~41.5 degrees in the XY plane.

total_height = 95.2
top_bar_height = 16.0
foot_height = 16.0
stem_width = 16.0
thickness = 16.0

top_bar_length = 101.2
x_top_max = top_bar_length / 2.0   # 50.6
x_top_min = -top_bar_length / 2.0  # -50.6

x_stem_right = stem_width / 2.0    # 8.0
x_stem_left = -stem_width / 2.0    # -8.0

# Foot extends to the left (towards negative local X)
x_foot_end = -45.5

z_top_bot = total_height - top_bar_height  # 79.2
z_foot_top = foot_height                   # 16.0

# 2D profile points in XZ plane
profile_pts = [
    (x_stem_right, 0.0),
    (x_stem_right, z_top_bot),
    (x_top_max, z_top_bot),
    (x_top_max, total_height),
    (x_top_min, total_height),
    (x_top_min, z_top_bot),
    (x_stem_left, z_top_bot),
    (x_stem_left, z_foot_top),
    (x_foot_end, z_foot_top),
    (x_foot_end, 0.0),
]

# Create the solid by extruding the profile symmetrically along Y
solid = (
    cq.Workplane("XZ")
    .polyline(profile_pts)
    .close()
    .extrude(thickness, both=True)
)

# Fillet profile corner edges (parallel to Y axis)
solid = solid.edges("|Y").fillet(3.5)

# Round the perimeter edges with a small fillet
try:
    solid = solid.edges().fillet(1.0)
except Exception:
    pass

# Rotate around Z by 41.5 degrees to match the target camera views and bounding box
result = solid.rotate((0, 0, 0), (0, 0, 1), 41.5)
