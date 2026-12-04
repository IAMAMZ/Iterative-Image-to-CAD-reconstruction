import cadquery as cq
import math

# Bounding dimensions from photos / specification
# Box: ~56.7 x 23.9 x 36.5 (X x Y x Z)
L_base = 56.7   # Maximum length along X
W_base = 23.9   # Maximum width along Y at Z=0
H_total = 36.5  # Total height along Z

# Draft angles (degrees)
draft_y = 5.0   # Side draft angle (inward towards +Z)
draft_x = 4.0   # End draft angle (inward towards +Z)

# X coordinates for profile in XZ plane
x_back_base = L_base / 2.0    # +28.35
x_front_base = -L_base / 2.0  # -28.35

# Back wall leans inward towards -X
x_back_top = x_back_base - H_total * math.tan(math.radians(draft_x))

# Top flat section length
top_flat_len = 12.0
x_ramp_top = x_back_top - top_flat_len

# Low front end height
z_low = 7.5
x_front_low = x_front_base + z_low * math.tan(math.radians(draft_x))

# Ramp lower transition
x_ramp_bot = -21.0
z_ramp_bot = 11.5
x_arc_mid = -25.2
z_arc_mid = 9.2

# Solid A: XZ profile extruded along Y
pts_xz = [
    (x_front_base, 0.0),
    (x_back_base, 0.0),
    (x_back_top, H_total),
    (x_ramp_top, H_total),
    (x_ramp_bot, z_ramp_bot),
]

solid_a = (
    cq.Workplane("XZ")
    .polyline(pts_xz)
    .threePointArc((x_arc_mid, z_arc_mid), (x_front_low, z_low))
    .close()
    .extrude(W_base + 10.0, both=True)
)

# Solid B: YZ profile (trapezoid with draft) extruded along X
h_extra = 45.0
y_base = W_base / 2.0
y_top = y_base - h_extra * math.tan(math.radians(draft_y))

pts_yz = [
    (-y_base, 0.0),
    (y_base, 0.0),
    (y_top, h_extra),
    (-y_top, h_extra),
]

solid_b = (
    cq.Workplane("YZ")
    .polyline(pts_yz)
    .close()
    .extrude(L_base + 10.0, both=True)
)

# Intersect to create the drafted wedge body
result = solid_a.intersect(solid_b)

# Safely fillet corner edges
try:
    # Select nearly-vertical corner edges (along the 4 corners of the wedge)
    corner_edges = result.edges(
        cq.selectors.PredicateSelector(
            lambda e: (e.Center().x > 15.0 or e.Center().x < -24.0)
            and abs(e.tangentAt(0.5).z) > 0.7
        )
    )
    result = corner_edges.fillet(2.0)
except Exception:
    pass

# Safely fillet the top edges
try:
    top_edges = result.edges(
        cq.selectors.PredicateSelector(lambda e: e.Center().z > 35.5)
    )
    result = top_edges.fillet(1.0)
except Exception:
    pass
