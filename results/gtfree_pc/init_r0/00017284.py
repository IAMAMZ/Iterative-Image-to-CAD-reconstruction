import cadquery as cq

# Dimensions
W_cube = 48.0
L_cube = 48.0
H_cube = 48.0

W_ramp = 32.0
L_ramp = 80.0
H_ramp = 28.0

# Main cube block at +X
cube = cq.Workplane("XY").box(W_cube, L_cube, H_cube, centered=False)

# Triangular ramp at -X, sloping down towards +Y
ramp = (
    cq.Workplane("YZ", origin=(-W_ramp, 0, 0))
    .polyline([(0, 0), (L_ramp, 0), (0, H_ramp)])
    .close()
    .extrude(W_ramp)
)

result = cube.union(ramp)
