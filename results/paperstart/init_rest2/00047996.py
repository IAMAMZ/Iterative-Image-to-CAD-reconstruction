import cadquery as cq

# Overall dimensions
# Bounding box fits inside 70.6 x 68.0 x 94.5
# Main body: tall block
main_dx = 46.0  # along X
main_dy = 32.0  # along Y
main_dz = 70.0  # along Z

# Main block centered appropriately
# Let main body go from X = -16 to +30, Y = -16 to +16, Z = 0 to 70
x_min, x_max = -16.0, 30.0
y_min, y_max = -16.0, 16.0
z_base = 0.0
z_top = 70.0

# Create the main body
main_body = (
    cq.Workplane("XY")
    .box(main_dx, main_dy, main_dz, centered=(False, False, False))
    .translate((x_min, y_min, z_base))
)

# Fillet vertical corners of the main body
main_body = (
    main_body
    .edges("|Z")
    .fillet(3.0)
)

# Raised ridge/lip on the top face at (+X, -Y) corner
# Length along X: from about X = 5 to X = 30 (dx = 25)
# Width along Y: from Y = -16 to Y = -4 (dy = 12)
# Height: 8 mm (from Z = 70 to 78)
ridge_dx = 25.0
ridge_dy = 12.0
ridge_dz = 8.0

ridge = (
    cq.Workplane("XY")
    .box(ridge_dx, ridge_dy, ridge_dz, centered=(False, False, False))
    .translate((x_max - ridge_dx, y_min, z_top))
)

# Fillet outer vertical corner and top edges of ridge
ridge = ridge.edges("|Z").fillet(2.0)
ridge = ridge.edges(">Z").fillet(1.5)

# Foot/flange at the (-X, +Y) corner
# Two stepped levels:
# Upper step: extends in -X from x_min (-16) to -26, and in +Y from Y = 2 to +26
step1_dx = 11.0  # from -27 to -16
step1_dy = 24.0  # from +2 to +26 (extends past y_max=16 by 10mm)
step1_dz = 12.0  # height from Z = 0

step1 = (
    cq.Workplane("XY")
    .box(step1_dx, step1_dy, step1_dz, centered=(False, False, False))
    .translate((x_min - step1_dx, y_max - 14.0, 0))
)
step1 = step1.edges("|Z").fillet(2.0)

# Lower step: extends further in -X from -27 to -37
step2_dx = 11.0  # from -38 to -27
step2_dy = 16.0  # from +10 to +26
step2_dz = 6.0   # height from Z = 0

step2 = (
    cq.Workplane("XY")
    .box(step2_dx, step2_dy, step2_dz, centered=(False, False, False))
    .translate((x_min - step1_dx - step2_dx, y_max - 6.0, 0))
)
step2 = step2.edges("|Z").fillet(2.0)

# Combine everything
result = main_body.union(ridge).union(step1).union(step2)

# Apply gentle top filleting
try:
    result = result.edges(">Z and (not <X[-20])").fillet(1.0)
except Exception:
    pass
