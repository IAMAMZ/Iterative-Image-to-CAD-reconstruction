import cadquery as cq

# Dimensions
length = 348.0       # Y direction (longest side)
width = 232.0        # X direction
height = 8.0         # Z direction
rim_width = 11.0     # Width of the border rim
recess_depth = 3.0   # Depth of the inner recess
outer_radius = 8.0   # Corner radius of the outer body
inner_radius = 4.0   # Corner radius of the recess

# Base plate with rounded corners
base = (
    cq.Workplane("XY")
    .box(width, length, height)
    .edges("|Z")
    .fillet(outer_radius)
)

# Recess pocket
inner_w = width - 2 * rim_width
inner_l = length - 2 * rim_width

pocket = (
    cq.Workplane("XY", origin=(0, 0, height / 2 - recess_depth))
    .rect(inner_w, inner_l)
    .extrude(recess_depth + 1.0)
    .edges("|Z")
    .fillet(inner_radius)
)

result = base.cut(pocket)
