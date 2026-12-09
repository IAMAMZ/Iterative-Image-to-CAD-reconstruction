import cadquery as cq

# Dimensions
total_width = 56.1  # along X
total_height = 36.0  # along Z
total_length = 36.0  # along Y

half_width = total_width / 2.0  # 28.05

# Outer faceted profile coordinates (in XZ plane)
# Top face width: 28.0 (from -14.0 to +14.0)
x_top = 14.0
z_top = total_height

# First facet ridge
x_mid = 22.5
z_mid = 25.5

# Second facet ridge (top of vertical leg)
x_leg = half_width
z_leg = 10.0

# Inner arch dimensions
r_inner = 20.5
z_arch_center = 9.5  # height of arch spring line
z_arch_apex = z_arch_center + r_inner  # 30.0

# Build cross-section in XZ plane and extrude along Y
result = (
    cq.Workplane("XZ")
    .moveTo(-x_top, z_top)
    .lineTo(x_top, z_top)
    .lineTo(x_mid, z_mid)
    .lineTo(x_leg, z_leg)
    .lineTo(x_leg, 0.0)
    .lineTo(r_inner, 0.0)
    .lineTo(r_inner, z_arch_center)
    .threePointArc((0.0, z_arch_apex), (-r_inner, z_arch_center))
    .lineTo(-r_inner, 0.0)
    .lineTo(-x_leg, 0.0)
    .lineTo(-x_leg, z_leg)
    .lineTo(-x_mid, z_mid)
    .close()
    .extrude(total_length)
)
