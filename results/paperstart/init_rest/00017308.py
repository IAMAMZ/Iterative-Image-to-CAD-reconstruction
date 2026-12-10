import cadquery as cq

# Base plate dimensions
base_length = 96.0  # along Y
base_width = 75.0   # along X
base_height = 6.0   # along Z

# Upright block dimensions (before trough cutout)
block_length = 72.0  # along Y (from Y = -36 to +36)
total_height = 35.0  # along Z

# Cylindrical trough
trough_radius = 28.0  # diameter = 56, centered at Y = 0, Z = 35

# Build the base plate
base = cq.Workplane("XY").box(base_width, base_length, base_height, centered=(True, True, False))

# Build the central upright block
block = cq.Workplane("XY").box(base_width, block_length, total_height, centered=(True, True, False))

# Cut the cylindrical trough along X
cylinder = (
    cq.Workplane("YZ", origin=(-base_width, 0, total_height))
    .circle(trough_radius)
    .extrude(base_width * 2)
)

result = base.union(block).cut(cylinder)
