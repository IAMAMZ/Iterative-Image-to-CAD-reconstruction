import cadquery as cq

# Unit size for the Y-pentomino (planar pentacube)
u = 27.4 / 4.0

# 2D cross-section on the XY plane:
# Main bar has width u (X: 0 to u) and length 4*u (Y: -2*u to 2*u)
# Tab has size u x u (X: -u to 0, Y: -u to 0)
pts = [
    (u, -2 * u),
    (u, 2 * u),
    (0, 2 * u),
    (0, 0),
    (-u, 0),
    (-u, -u),
    (0, -u),
    (0, -2 * u),
]

result = cq.Workplane("XY").polyline(pts).close().extrude(u)
