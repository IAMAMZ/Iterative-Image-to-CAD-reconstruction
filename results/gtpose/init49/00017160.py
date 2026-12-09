import cadquery as cq

# Dimensions
total_length = 61.1
total_width = 28.5
total_height = 24.5

base_thickness = 4.5
trough_radius = 13.0
trough_bottom = base_thickness
trough_center_z = trough_bottom + trough_radius

wall_thickness = 5.5
wall_inner_x = trough_radius
wall_outer_x = wall_inner_x + wall_thickness
half_length = total_length / 2.0

# 2D cross-section on the XZ plane
result = (
    cq.Workplane("XZ")
    .moveTo(-half_length, 0)
    .lineTo(-half_length, base_thickness)
    .lineTo(-wall_outer_x, base_thickness)
    .lineTo(-wall_outer_x, total_height)
    .lineTo(-wall_inner_x, total_height)
    .lineTo(-wall_inner_x, trough_center_z)
    .threePointArc((0, trough_bottom), (wall_inner_x, trough_center_z))
    .lineTo(wall_inner_x, total_height)
    .lineTo(wall_outer_x, total_height)
    .lineTo(wall_outer_x, base_thickness)
    .lineTo(half_length, base_thickness)
    .lineTo(half_length, 0)
    .close()
    .extrude(total_width / 2.0, both=True)
)

# Fillets
result = result.edges(cq.NearestToPointSelector((wall_outer_x, 0, base_thickness))).fillet(2.0)
result = result.edges(cq.NearestToPointSelector((-wall_outer_x, 0, base_thickness))).fillet(2.0)
result = result.edges(cq.NearestToPointSelector((wall_outer_x, 0, total_height))).fillet(1.0)
result = result.edges(cq.NearestToPointSelector((-wall_outer_x, 0, total_height))).fillet(1.0)
result = result.edges(cq.NearestToPointSelector((half_length, 0, base_thickness))).fillet(1.0)
result = result.edges(cq.NearestToPointSelector((-half_length, 0, base_thickness))).fillet(1.0)
