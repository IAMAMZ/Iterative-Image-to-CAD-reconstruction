import cadquery as cq

# Dimensions
L_y = 113.4       # Total length along Y
W_x = 50.0        # Total width along X
H_z = 38.0        # Total height along Z
t_base = 8.5      # Base plate thickness
R = 27.0          # Radius of the semicircular cradle
t_wall = 8.5      # Wall thickness of the uprights
Y_block = R + t_wall  # Half-length of the central raised section (35.5)

# Base plate with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(W_x, L_y, t_base, centered=(True, True, False))
    .edges("|Z")
    .fillet(4.0)
)

# Central block
block = (
    cq.Workplane("XY", origin=(0, 0, t_base))
    .box(W_x, 2 * Y_block, H_z - t_base, centered=(True, True, False))
)

# Semicircular cradle cutout along X axis
cutter = (
    cq.Workplane("YZ", origin=(0, 0, H_z))
    .circle(R)
    .extrude(W_x * 2, both=True)
)

# Final part
result = base.union(block).cut(cutter)
