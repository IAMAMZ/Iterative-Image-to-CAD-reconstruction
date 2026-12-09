import cadquery as cq

# Overall dimensions
length = 60.0
width = 30.0
height = 25.0
base_th = 5.0
upright_x = 20.0   # outer face of uprights at X = ±20
r_cyl = 16.0       # radius of the cradle cutout (32 mm diameter)

# Base plate with rounded vertical corners
base = cq.Workplane("XY").box(length, width, base_th, centered=(True, True, False))
base = base.edges("|Z").fillet(2.0)

# Central upright block
block_len = upright_x * 2.0
block_height = height - base_th
block = (
    cq.Workplane("XY", origin=(0, 0, base_th))
    .box(block_len, width, block_height, centered=(True, True, False))
)

# Combine base and upright block
part = base.union(block)

# Semicircular cradle cut along Y axis
cutter = (
    cq.Workplane("XZ", origin=(0, 0, height))
    .circle(r_cyl)
    .extrude(width + 10.0, both=True)
)

result = part.cut(cutter)
