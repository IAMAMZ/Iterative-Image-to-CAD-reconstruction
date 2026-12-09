import cadquery as cq

# Dimensions based on photos and silhouette bounds:
# Bounding box is within 79.4 x 80.6 x 94.5 (X x Y x Z)
# The part consists of a main square block (cube) and an attached inclined ramp (wedge).
# Cube is on the +X side, ramp is on the -X side.
# Both share a flat back at Y = 0 and flat base on the table at Z = 0.
# The ramp extends forward along +Y, sloping down to the table.

W_c = 38.0        # Cube width (along X)
L_c = 38.0        # Cube length (along Y)
H_c = 42.0        # Cube height (along Z)

W_r = 26.0        # Ramp width (along X)
L_r = 74.0        # Ramp total length (along Y)
H_r_back = 39.0   # Ramp height at the back (Y = 0)
H_r_front = 4.0   # Ramp height at the front tip (Y = L_r)

# 1. Main block (cube)
cube = cq.Workplane("XY").box(W_c, L_c, H_c, centered=False)

# 2. Wedge ramp
# Drawn on the YZ plane at X = -W_r, extruding by W_r towards +X to meet the cube at X = 0
ramp_pts = [
    (0.0, 0.0),
    (L_r, 0.0),
    (L_r, H_r_front),
    (0.0, H_r_back),
]

ramp = (
    cq.Workplane("YZ", origin=(-W_r, 0, 0))
    .polyline(ramp_pts)
    .close()
    .extrude(W_r)
)

# Combine the two parts into a single solid
result = cube.union(ramp)

# Apply gentle fillets to top edges and outer corners
try:
    result = result.faces(">Z").fillet(2.0)
except Exception:
    pass

try:
    # Round the front edge of the ramp
    result = result.edges(">Y and >Z").fillet(2.0)
except Exception:
    pass

try:
    # Round the outer corner of the cube
    result = result.edges("|Z and >X").fillet(2.0)
except Exception:
    pass
