import cadquery as cq

# Dimensions
L_x = 90.0        # Total length along X
W_y = 90.0        # Total width along Y
H_back = 40.0     # Total height at the back
H_front = 7.0     # Front step height
bar_x = 20.0      # Thickness of the raised bar at the back
step_z = 12.0     # Height of step from raised bar down to slope

# Coordinates in X-Z plane (centered in X)
x_front = -L_x / 2.0
x_back = L_x / 2.0
x_step = x_back - bar_x
z_slope_top = H_back - step_z

# Profile of the wedge with raised bar
pts = [
    (x_front, 0.0),
    (x_back, 0.0),
    (x_back, H_back),
    (x_step, H_back),
    (x_step, z_slope_top),
    (x_front, H_front),
]

# Create base solid extruded along Y
result = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(W_y / 2.0, both=True)
)

# Fillet vertical corners
result = result.edges("|Z").fillet(3.0)

# Fillet top edges of the raised bar
try:
    result = result.faces(">Z").edges().fillet(1.5)
except Exception:
    pass
