import cadquery as cq
import math

# Overall dimensions
total_length = 76.9  # along Y
width = 30.0         # along X
height = 26.5        # along Z
tab_height = 5.5
tab_y_outer = total_length / 2.0  # 38.45

upright_y_outer = 24.0
upright_y_inner = 18.5
cradle_r = 18.5
cradle_bottom_z = tab_height
cradle_center_z = cradle_bottom_z + cradle_r  # 24.0

fillet_r = 3.5
chamfer_size = 1.5

# Base plate with rounded corners
base = (
    cq.Workplane("XY")
    .box(width, total_length, tab_height, centered=(True, True, False))
    .edges("|Z")
    .fillet(3.0)
)

# Coordinates for fillet arcs between base tabs and uprights
f_cen_y = upright_y_outer + fillet_r
f_cen_z = tab_height + fillet_r
f_mid_y = f_cen_y - fillet_r * math.cos(math.pi / 4.0)
f_mid_z = f_cen_z - fillet_r * math.sin(math.pi / 4.0)

# 2D saddle profile on YZ plane
saddle_profile = (
    cq.Workplane("YZ")
    .moveTo(f_cen_y, 0)
    .lineTo(f_cen_y, tab_height)
    .threePointArc((f_mid_y, f_mid_z), (upright_y_outer, f_cen_z))
    .lineTo(upright_y_outer, height - chamfer_size)
    .lineTo(upright_y_outer - chamfer_size, height)
    .lineTo(upright_y_inner, height)
    .lineTo(upright_y_inner, cradle_center_z)
    .threePointArc((0, cradle_bottom_z), (-upright_y_inner, cradle_center_z))
    .lineTo(-upright_y_inner, height)
    .lineTo(-(upright_y_outer - chamfer_size), height)
    .lineTo(-upright_y_outer, height - chamfer_size)
    .lineTo(-upright_y_outer, f_cen_z)
    .threePointArc((-f_mid_y, f_mid_z), (-f_cen_y, tab_height))
    .lineTo(-f_cen_y, 0)
    .close()
)

# Extrude saddle along X and combine with base
saddle = saddle_profile.extrude(width / 2.0, both=True)
result = base.union(saddle)
