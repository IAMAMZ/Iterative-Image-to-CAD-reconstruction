import cadquery as cq

# Dimensions determined from bounding box and geometric analysis
L = 101.6
W = 28.0
H = 21.6
R = 10.0
theta = 27.8

# Base solid: extrusion of rectangular body with rounded end
base = (
    cq.Workplane("XY")
    .moveTo(L, -W / 2)
    .lineTo(L, W / 2)
    .lineTo(W / 2, W / 2)
    .threePointArc((0, 0), (W / 2, -W / 2))
    .close()
    .extrude(H)
)

# Fillet top edges along the sides and around the rounded end,
# leaving the flat end face at x = L sharp
part = (
    base.faces(">Z")
    .edges()
    .filter(lambda e: e.Center().x < L - 0.1)
    .fillet(R)
)

# Rotate to match the observed orientation on the table
result = part.rotate((0, 0, 0), (0, 0, 1), theta)
