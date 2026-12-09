import cadquery as cq

# Dimensions
total_height = 45.8
total_width = 30.6
total_thickness = 11.6

bar_thickness = 7.8
stem_width = 7.8
foot_height = 7.8

# The stem is centered on X=0
# Top bar extends from -total_width/2 to +total_width/2
x_left = -total_width / 2.0   # -15.3
x_right = total_width / 2.0   # +15.3
stem_left = -stem_width / 2.0  # -3.9
stem_right = stem_width / 2.0  # +3.9

# Foot extends to the left (-X)
foot_left = -12.0

z_top = total_height           # 45.8
z_top_bar_bottom = total_height - bar_thickness  # 38.0
z_foot_top = foot_height       # 7.8
z_bottom = 0.0

# Profile in XZ plane (local x = +X, local y = +Z)
pts = [
    (x_right, z_top),
    (x_left, z_top),
    (x_left, z_top_bar_bottom),
    (stem_left, z_top_bar_bottom),
    (stem_left, z_foot_top),
    (foot_left, z_foot_top),
    (foot_left, z_bottom),
    (stem_right, z_bottom),
    (stem_right, z_top_bar_bottom),
    (x_right, z_top_bar_bottom),
]

# Extrude symmetrically about Y=0
# cq.Workplane("XZ") extrudes towards -Y, so starting at +Y/2 extrudes to -Y/2
result = (
    cq.Workplane("XZ", origin=(0, total_thickness / 2.0, 0))
    .polyline(pts)
    .close()
    .extrude(total_thickness)
    .edges()
    .fillet(1.0)
)
