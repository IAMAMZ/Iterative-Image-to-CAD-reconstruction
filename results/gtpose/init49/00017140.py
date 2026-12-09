import cadquery as cq

# Dimensions based on overall bounding box ~ 35.6 x 23.1 x 36.1
block_x = 21.0
block_y = 23.1
block_z = 36.0

ramp_dx = 14.6
ramp_y = 14.5
ramp_z_top = 13.5
ramp_z_shelf = 2.5
ramp_z_tip = 2.2

# Main block
# Centering or placing at origin:
# Let block be from X = -block_x to 0, Y = -block_y to 0, Z = 0 to block_z
# Back face is at Y = 0, front face at Y = -block_y
block = (
    cq.Workplane("XY")
    .box(block_x, block_y, block_z, centered=(False, False, False))
    .translate((-block_x, -block_y, 0))
)

# Ramp profile in XZ plane, extruded along -Y
# Attached to the +X face of the block (X = 0)
# Ramp runs from Y = 0 to Y = -ramp_y (flush with back face Y = 0)
ramp_pts = [
    (0, 0),
    (0, ramp_z_top),
    (ramp_z_shelf, ramp_z_top),
    (ramp_dx - 1.0, ramp_z_tip),
    (ramp_dx, ramp_z_tip * 0.7),
    (ramp_dx, 0),
]

ramp = (
    cq.Workplane("XZ", origin=(0, 0, 0))
    .polyline(ramp_pts)
    .close()
    .extrude(ramp_y)  # Extrudes towards -Y
)

# Combine block and ramp
result = block.union(ramp)

# Add small fillets to the tip of the ramp
try:
    result = result.edges(
        cq.selectors.NearestToPointSelector((ramp_dx, -ramp_y / 2.0, ramp_z_tip * 0.7))
    ).fillet(1.0)
except Exception:
    pass
