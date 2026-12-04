import cadquery as cq

# Dimensions
L = 49.0
W = 15.0
h_base = 1.0
R = W / 2.0
H = h_base + R

# Cross section profile in YZ plane at X = -L/2
# A flat bottom, short vertical sides, and a semicircular top
profile = (
    cq.Workplane("YZ", origin=(-L / 2, 0, 0))
    .moveTo(-W / 2, 0)
    .lineTo(W / 2, 0)
    .lineTo(W / 2, h_base)
    .threePointArc((0, H), (-W / 2, h_base))
    .close()
)

# Extrude along +X
body = profile.extrude(L)

# Cut the chamfers at the -X end
cut_w = 4.0
cut_tool = (
    cq.Workplane("XY", origin=(-L / 2, 0, -1))
    .moveTo(0, W / 2)
    .lineTo(cut_w, W / 2)
    .lineTo(0, W / 2 - cut_w)
    .close()
    .extrude(H + 2)
)

cut_tool2 = (
    cq.Workplane("XY", origin=(-L / 2, 0, -1))
    .moveTo(0, -W / 2)
    .lineTo(cut_w, -W / 2)
    .lineTo(0, -(W / 2 - cut_w))
    .close()
    .extrude(H + 2)
)

result = body.cut(cut_tool).cut(cut_tool2)
