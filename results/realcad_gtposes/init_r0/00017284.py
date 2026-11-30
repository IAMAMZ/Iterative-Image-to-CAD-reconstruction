import cadquery as cq

# Dimensions based on bounding box 33.8 x 22.7 x 34.3 (X x Y x Z)
total_x = 33.8
total_y = 22.7
total_z = 34.3

# The main tall block
block_x = 18.5
block_y = 22.7
block_z = 34.3

# The ramp/wedge attached to the +X face of the block
# It extends in +X from block_x to total_x
ramp_dx = total_x - block_x  # ~ 15.3
ramp_y = 12.0                # ramp occupies part of the Y-width
ramp_z = 22.5                # height where the ramp attaches to the block

# Main block centered on Y=0 or positioned along Y
# Looking at the views, the block is at the back-left (-X, -Y) or full width
# Build the block:
block = (
    cq.Workplane("XY")
    .box(block_x, block_y, block_z, centered=(False, True, False))
)

# Build the wedge on the +X side:
# Wedge profile in XZ plane:
# Starts at x = block_x, z = ramp_z
# Slopes down to x = total_x, z = 0
# Extends in Y from y = -block_y/2 to y = -block_y/2 + ramp_y (or offset)
wedge_pts = [
    (block_x, 0),
    (total_x, 0),
    (block_x, ramp_z)
]

# The ramp is flush with one side (the +Y side in v3/v4 or -Y side)
# In v4 (looking from +X), the ramp is on the +Y side:
y_start = block_y / 2 - ramp_y
y_end = block_y / 2

wedge = (
    cq.Workplane("XZ", origin=(0, y_start, 0))
    .polyline(wedge_pts)
    .close()
    .extrude(ramp_y)
)

result = block.union(wedge)
