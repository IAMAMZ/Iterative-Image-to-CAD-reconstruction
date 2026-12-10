import cadquery as cq

# Dimensions
L_x = 90.0
L_y = 90.0
h_front = 10.0
h_ramp = 42.0
H_bar = 63.0
bar_x_len = 25.0

x_front = -L_x / 2.0
x_back = L_x / 2.0
x_bar = x_back - bar_x_len

# Height of the ramp where it meets the front of the bar
z_step = h_front + (h_ramp - h_front) * (x_bar - x_front) / L_x

# Profile A (-Y side): ramp up to the raised bar
pts_A = [
    (x_front, 0.0),
    (x_back, 0.0),
    (x_back, H_bar),
    (x_bar, H_bar),
    (x_bar, z_step),
    (x_front, h_front),
]

partA = (
    cq.Workplane("XZ", origin=(0, 0, 0))
    .polyline(pts_A)
    .close()
    .extrude(L_y / 2.0)  # extrudes towards -Y (from y=0 to y=-L_y/2)
)

# Profile B (+Y side): full ramp to the back
pts_B = [
    (x_front, 0.0),
    (x_back, 0.0),
    (x_back, h_ramp),
    (x_front, h_front),
]

partB = (
    cq.Workplane("XZ", origin=(0, L_y / 2.0, 0))
    .polyline(pts_B)
    .close()
    .extrude(L_y / 2.0)  # extrudes towards -Y (from y=+L_y/2 to y=0)
)

# Combine both halves
result = partA.union(partB)

# Fillet the top perimeter edges of the raised bar
result = result.faces(">Z").edges().fillet(3.0)
