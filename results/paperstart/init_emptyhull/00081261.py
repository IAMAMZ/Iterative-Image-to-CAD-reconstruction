import cadquery as cq

# Overall dimensions from calibrated depth map
length = 91.8  # X
width = 55.4   # Y
height = 47.6  # Z

# Feature parameters
lid_height = 14.5
z_seam = height - lid_height
groove_half_h = 0.5
groove_d = 0.8

rim_width = 2.8
recess_depth = 1.2
top_chamfer = 0.8

# Create main body
result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

# Chamfer top outer edge
result = result.edges(">Z").chamfer(top_chamfer)

# Recess top face inside rim
result = (
    result.faces(">Z")
    .workplane()
    .rect(length - 2 * rim_width, width - 2 * rim_width)
    .cutBlind(-recess_depth)
)

# Cut horizontal seam groove around the perimeter
cutter = (
    cq.Workplane("XY", origin=(0, 0, z_seam))
    .rect(length + 10, width + 10)
    .rect(length - 2 * groove_d, width - 2 * groove_d)
    .extrude(groove_half_h, both=True)
)
result = result.cut(cutter)
