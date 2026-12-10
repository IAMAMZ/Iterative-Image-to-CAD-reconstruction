import cadquery as cq

# Dimensions of the rectangular tray
length = 84.5
width = 44.0
height = 8.6
wall_thickness = 2.5
floor_thickness = 2.0
corner_radius = 2.5
inner_radius = 1.5
rotation_angle = 33.5

# Outer body with rounded vertical corners
outer = (
    cq.Workplane("XY")
    .rect(length, width)
    .extrude(height)
    .edges("|Z")
    .fillet(corner_radius)
)

# Inner pocket to hollow out the tray
pocket = (
    cq.Workplane("XY")
    .workplane(offset=floor_thickness)
    .rect(length - 2 * wall_thickness, width - 2 * wall_thickness)
    .extrude(height)
    .edges("|Z")
    .fillet(inner_radius)
)

# Cut the pocket and rotate to match the part's orientation in the camera frame
result = outer.cut(pocket).rotate((0, 0, 0), (0, 0, 1), rotation_angle)
