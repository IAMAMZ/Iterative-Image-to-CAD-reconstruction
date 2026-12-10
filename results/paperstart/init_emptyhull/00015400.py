import cadquery as cq

# Bounding box: 99.0 x 38.9 x 28.2
span = 99.0
length = 38.9
height = 28.2

half_span = span / 2.0  # 49.5
top_width = 48.0
half_top = top_width / 2.0  # 24.0
z_kink = 13.5  # height where vertical outer wall transitions to chamfer

foot_thickness = 6.5
x_inner_foot = half_span - foot_thickness  # 43.0
arch_top_z = 21.5  # height of inner arch apex

# Profile on XZ plane
profile = (
    cq.Workplane("XZ")
    .moveTo(-half_span, 0)
    .lineTo(-x_inner_foot, 0)
    .threePointArc((0, arch_top_z), (x_inner_foot, 0))
    .lineTo(half_span, 0)
    .lineTo(half_span, z_kink)
    .lineTo(half_top, height)
    .lineTo(-half_top, height)
    .lineTo(-half_span, z_kink)
    .close()
)

result = profile.extrude(length / 2.0, both=True)
