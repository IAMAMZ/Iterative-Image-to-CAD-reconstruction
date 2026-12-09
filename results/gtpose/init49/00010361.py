import cadquery as cq
import math

# Overall dimensions
W = 90.0          # Width across X
L_base = 100.0    # Length of base plate along +Y
T_base = 7.5      # Thickness of base plate
T_up = 7.5        # Thickness of upright plate
L_up = 125.0      # Length of upright plate
tilt_deg = 15.0   # Tilt backwards from vertical towards -Y
tilt = math.radians(tilt_deg)
Z_step = 14.0     # Height of vertical rear step

# Key vertices in YZ plane
y_rear_top = -L_up * math.sin(tilt)
z_rear_top = Z_step + L_up * math.cos(tilt)

y_front_top = y_rear_top + T_up * math.cos(tilt)
z_front_top = z_rear_top + T_up * math.sin(tilt)

# Intersection of front face of upright plate with top of base plate (Z = T_base)
s_bottom = (T_base - Z_step - T_up * math.sin(tilt)) / math.cos(tilt)
y_inner = -s_bottom * math.sin(tilt) + T_up * math.cos(tilt)
z_inner = T_base

# Profile in YZ plane (local x = Y, local y = Z)
pts = [
    (L_base, 0.0),
    (0.0, 0.0),
    (0.0, Z_step),
    (y_rear_top, z_rear_top),
    (y_front_top, z_front_top),
    (y_inner, z_inner),
    (L_base, T_base),
]

# Extrude main L-shaped body centered on X
result = (
    cq.Workplane("YZ", origin=(-W / 2.0, 0, 0))
    .polyline(pts)
    .close()
    .extrude(W)
)

# Inner corner fillet between base and upright
result = result.edges(cq.selectors.NearestToPointSelector((0, y_inner, z_inner))).fillet(5.0)

# Round front vertical corners of base plate
result = result.edges(">Y and |Z").fillet(4.0)

# Round top corners of upright plate
y_top_cen = (y_rear_top + y_front_top) / 2.0
z_top_cen = (z_rear_top + z_front_top) / 2.0
result = result.edges(cq.selectors.NearestToPointSelector((-W / 2.0, y_top_cen, z_top_cen))).fillet(4.0)
result = result.edges(cq.selectors.NearestToPointSelector((W / 2.0, y_top_cen, z_top_cen))).fillet(4.0)

# Pocket in base plate
p_base_w = 80.0
p_base_y_min = 18.0
p_base_y_max = L_base - 5.0
p_base_l = p_base_y_max - p_base_y_min
p_base_y_cen = (p_base_y_min + p_base_y_max) / 2.0
p_depth = 2.2

base_pocket = (
    cq.Workplane("XY", origin=(0, p_base_y_cen, T_base - p_depth))
    .rect(p_base_w, p_base_l)
    .extrude(p_depth + 2.0)
    .edges("|Z")
    .fillet(3.0)
)
result = result.cut(base_pocket)

# Pocket in upright plate
p_up_w = 80.0
s_min = s_bottom + 18.0
s_max = L_up - 5.0
p_up_l = s_max - s_min
s_cen = (s_min + s_max) / 2.0

p_up_y = -s_cen * math.sin(tilt) + T_up * math.cos(tilt)
p_up_z = Z_step + s_cen * math.cos(tilt) + T_up * math.sin(tilt)

up_pocket = (
    cq.Workplane("XZ", origin=(0, 1.0, 0))
    .rect(p_up_w, p_up_l)
    .extrude(p_depth + 1.0)
    .edges("|Y")
    .fillet(3.0)
    .rotate((0, 0, 0), (1, 0, 0), tilt_deg)
    .translate((0, p_up_y, p_up_z))
)
result = result.cut(up_pocket)
