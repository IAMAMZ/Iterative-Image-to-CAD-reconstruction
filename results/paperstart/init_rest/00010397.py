import cadquery as cq
import math

# Dimensions for the chevron bracket
W = 23.0        # Arm width
L = 61.5        # Arm length along centerline
H = 8.0         # Thickness
R = 3.0         # Corner fillet radius

# Geometry calculations
w_half = W / 2.0
cos45 = math.cos(math.radians(45))
sin45 = math.sin(math.radians(45))

x_outer_corner = -w_half / sin45
x_inner_corner = w_half / sin45

x_outer_tip = L * cos45 - w_half * sin45
y_outer_tip = L * sin45 + w_half * cos45

x_inner_tip = L * cos45 + w_half * sin45
y_inner_tip = L * sin45 - w_half * cos45

# 2D profile points
pts = [
    (x_outer_corner, 0.0),
    (x_outer_tip, y_outer_tip),
    (x_inner_tip, y_inner_tip),
    (x_inner_corner, 0.0),
    (x_inner_tip, -y_inner_tip),
    (x_outer_tip, -y_outer_tip),
]

# Create the 3D solid
result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(H)
    .edges("|Z")
    .fillet(R)
)
