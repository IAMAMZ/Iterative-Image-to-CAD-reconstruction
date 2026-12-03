import cadquery as cq

# Overall dimensions based on bounding box 32.8 x 31.5 x 25.2 (X x Y x Z)
length_x = 32.8
total_width_y = 31.5
total_height_z = 24.5

half_width = total_width_y / 2.0  # 15.75
top_half_width = 7.5
ridge_y = 13.5
ridge_z = 13.0

inner_radius = 12.5
leg_height = 6.5
inner_apex_z = leg_height + inner_radius  # 19.0

# 2D cross-section profile in YZ plane
# Local x = +Y, local y = +Z; extrude along +X from -length_x/2 to +length_x/2
profile = (
    cq.Workplane("YZ", origin=(-length_x / 2.0, 0, 0))
    .moveTo(half_width, 0)
    .lineTo(ridge_y, ridge_z)
    .lineTo(top_half_width, total_height_z)
    .lineTo(-top_half_width, total_height_z)
    .lineTo(-ridge_y, ridge_z)
    .lineTo(-half_width, 0)
    .lineTo(-inner_radius, 0)
    .lineTo(-inner_radius, leg_height)
    .threePointArc((0, inner_apex_z), (inner_radius, leg_height))
    .lineTo(inner_radius, 0)
    .close()
)

result = profile.extrude(length_x)
