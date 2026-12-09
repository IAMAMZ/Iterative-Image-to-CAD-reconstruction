import cadquery as cq

# Main dimensions
L = 86.0          # Total length
W = 36.0          # Total width
t_base = 8.5      # Base plate thickness
H_wall = 28.0     # Total height of the upright wall
t_wall = 10.0     # Wall thickness
c_u = 24.0        # Length of the tip taper along length
c_v = 8.0         # Width cut of the tip taper
s_w = 9.0         # Width of the slot
s_len = 38.0      # Length of the slot from the tip

# 2D profile points for the base plate
pts = [
    (-L / 2, -W / 2),
    (-L / 2, W / 2),
    (L / 2 - c_u, W / 2),
    (L / 2, W / 2 - c_v),
    (L / 2, -W / 2 + c_v),
    (L / 2 - c_u, -W / 2),
]

# Create base plate
base = cq.Workplane("XY").polyline(pts).close().extrude(t_base)

# Create vertical wall at the back
wall = (
    cq.Workplane("XY")
    .rect(t_wall, W)
    .extrude(H_wall - t_base)
    .translate((-L / 2 + t_wall / 2, 0, t_base))
)

part = base.union(wall)

# Cut the through-slot
slot = (
    cq.Workplane("XY")
    .rect(s_len + 10, s_w)
    .extrude(t_base + 10)
    .translate((L / 2 - s_len / 2 + 5, 0, -5))
)

part = part.cut(slot)

# Fillet the two outer corners at the front tip
p1 = (L / 2, W / 2 - c_v, t_base / 2)
p2 = (L / 2, -(W / 2 - c_v), t_base / 2)
part = part.edges(cq.selectors.NearestToPointSelector(p1)).fillet(2.0)
part = part.edges(cq.selectors.NearestToPointSelector(p2)).fillet(2.0)

# Rotate into the camera reference frame (wall at +X/-Y, tip at -X/+Y)
result = part.rotate((0, 0, 0), (0, 0, 1), 122.5)
