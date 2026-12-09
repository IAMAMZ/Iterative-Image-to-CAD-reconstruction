import cadquery as cq

# Overall dimensions
length = 60.0       # along Y
height = 22.0       # along Z
thickness = 3.6     # along X

corner_r = 2.5
rim = 2.0
pocket_depth = 2.2
boss_dia = 8.0
hole_dia = 3.2
csk_dia = 6.0
csk_angle = 90.0

# Base box
result = cq.Workplane("XY").box(thickness, length, height)

# Fillet the 4 corner edges parallel to X
result = result.edges("|X").fillet(corner_r)

# Recessed pocket cut from the back face (-X)
pocket_w = length - 2 * rim
pocket_h = height - 2 * rim
pocket_r = max(0.5, corner_r - rim)

pocket = (
    cq.Workplane("YZ", origin=(-thickness / 2 - 1.0, 0, 0))
    .rect(pocket_w, pocket_h)
    .extrude(pocket_depth + 1.0)
    .edges("|X")
    .fillet(pocket_r)
)
result = result.cut(pocket)

# Central boss retained inside the pocket
boss = (
    cq.Workplane("YZ", origin=(-thickness / 2 + pocket_depth, 0, 0))
    .circle(boss_dia / 2)
    .extrude(-pocket_depth)
)
result = result.union(boss)

# Central countersunk hole from the front face (+X)
result = (
    result.faces(">X")
    .workplane()
    .cskHole(hole_dia, csk_dia, csk_angle)
)
