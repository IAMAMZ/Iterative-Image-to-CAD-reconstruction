import cadquery as cq

# Main dimensions of the box
S = 23.5
H = 28.5
groove_width = 0.8
groove_depth = 0.8
fillet_radius = 0.4

# Create the main box body with slightly rounded edges typical of 3D prints
box = (
    cq.Workplane("XY")
    .box(S, S, H)
    .edges()
    .fillet(fillet_radius)
)

# Position of the lid seam (1/3 down from the top)
groove_z = H / 2.0 - H / 3.0

# Cutter for the horizontal seam line around all four sides
cutter = (
    cq.Workplane("XY", origin=(0, 0, groove_z))
    .rect(S + 10.0, S + 10.0)
    .rect(S - 2.0 * groove_depth, S - 2.0 * groove_depth)
    .extrude(groove_width / 2.0, both=True)
)

result = box.cut(cutter)

# Rotate the part around Z to align with the camera coordinate frame
result = result.rotate((0, 0, 0), (0, 0, 1), 30.0)
