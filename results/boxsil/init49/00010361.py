import cadquery as cq

# Overall dimensions ~ 51.7 x 45.0 x 61.7
width = 45.0
base_len = 46.5
base_th = 4.0
total_h = 61.7

# 1. Main L-shape profile extruded in XZ plane
# Back of upright has a slight lean and a step near the bottom
profile_pts = [
    (-base_len, 0.0),
    (0.0, 0.0),
    (0.6, 8.0),
    (-0.6, 8.0),
    (5.0, total_h),
    (1.4, total_h),
    (-4.2, 8.0),
    (-7.5, base_th),
    (-base_len, base_th),
]

result = (
    cq.Workplane("XZ")
    .polyline(profile_pts)
    .close()
    .extrude(width / 2.0, both=True)
)

# 2. Recessed pocket in base plate
base_pocket = (
    cq.Workplane("XY", origin=(-27.0, 0, base_th))
    .rect(34.0, width - 6.0)
    .extrude(-1.6)
)
result = result.cut(base_pocket)

# 3. Recessed pocket in upright plate
upright_pocket = (
    cq.Workplane("XZ")
    .moveTo(-4.2 + 0.3, 10.5)
    .lineTo(1.4 + 0.3, total_h - 2.5)
    .lineTo(1.4 - 1.5, total_h - 2.5)
    .lineTo(-4.2 - 1.5, 10.5)
    .close()
    .extrude((width - 6.0) / 2.0, both=True)
)
result = result.cut(upright_pocket)

# 4. Fillet front vertical corners of base
result = result.edges("|Z and <X").fillet(2.5)
