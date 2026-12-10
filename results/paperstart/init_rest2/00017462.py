import cadquery as cq

# Overall dimensions
W = 68.0
L = 88.0
H = 35.0
T_base = 11.0
T_wall = 12.0

# Chamfer and slot dimensions
W_front = 34.0
L_chamfer = 28.0
slot_w = 14.0
slot_l = 38.0

y_rear = -L / 2
y_front = L / 2
y_chamfer = y_front - L_chamfer

# Base plate outline in XY plane
base_pts = [
    (-W / 2, y_rear),
    (W / 2, y_rear),
    (W / 2, y_chamfer),
    (W_front / 2, y_front),
    (-W_front / 2, y_front),
    (-W / 2, y_chamfer),
]

base = (
    cq.Workplane("XY")
    .polyline(base_pts)
    .close()
    .extrude(T_base)
)

# Upright wall at rear (-Y)
wall = (
    cq.Workplane("XY")
    .transformed(offset=(0, y_rear + T_wall / 2, 0))
    .rect(W, T_wall)
    .extrude(H)
)

result = base.union(wall)

# Central slot cut at front (+Y)
slot = (
    cq.Workplane("XY", origin=(0, y_front - slot_l / 2 + 1.0, -1.0))
    .rect(slot_w, slot_l + 2.0)
    .extrude(T_base + 2.0)
)

result = result.cut(slot)
