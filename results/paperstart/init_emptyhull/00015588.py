import cadquery as cq

# Overall dimensions
L = 100.0      # Length along Y
H = 38.0       # Height along Z
T = 7.5        # Thickness along X

# Feature parameters
R = 4.0        # Corner fillet radius
c = 3.0        # Chamfer on front-top edge
w_rim = 3.5    # Back pocket rim width
d_p = 4.5      # Back pocket depth
r_boss = 6.0   # Back central boss radius
d_hole = 4.5   # Through-hole diameter
d_cs = 8.5     # Countersink diameter on front face

# 1. Base plate
base = (
    cq.Workplane("YZ")
    .rect(L, H)
    .extrude(T, both=True)
    .edges("|X")
    .fillet(R)
)

# 2. Cut 45-degree chamfer along the front-top edge (+X, +Z)
chamfer_cutter = (
    cq.Workplane("XZ")
    .polyline([
        (T / 2 - c, H / 2 + 2.0),
        (T / 2 + 2.0, H / 2 + 2.0),
        (T / 2 + 2.0, H / 2 - c),
        (T / 2, H / 2 - c),
        (T / 2 - c, H / 2),
    ])
    .close()
    .extrude(L + 20.0, both=True)
)
base = base.cut(chamfer_cutter)

# 3. Cut recessed pocket on back face (-X)
w_p = L - 2 * w_rim
h_p = H - 2 * w_rim
r_p = max(0.5, R - w_rim)

pocket = (
    cq.Workplane("YZ", origin=(-T / 2, 0, 0))
    .rect(w_p, h_p)
    .extrude(d_p)
    .edges("|X")
    .fillet(r_p)
)
base = base.cut(pocket)

# 4. Add central boss inside the pocket
boss = (
    cq.Workplane("YZ", origin=(-T / 2, 0, 0))
    .circle(r_boss)
    .extrude(d_p)
)
base = base.union(boss)

# 5. Central through-hole with countersink on the front face (+X)
result = (
    base.faces(">X")
    .workplane()
    .cskHole(d_hole, d_cs, 90.0)
)
