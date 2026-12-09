import cadquery as cq

# Overall dimensions
x_lid = 42.0
y_lid = 95.7
z_total = 36.0
z_seam = 13.0

# Inset of the base relative to the lid
step = 1.4
x_base = x_lid - 2 * step
y_base = y_lid - 2 * step

# Fillet radii
r_lid = 3.0
r_base = 2.0
r_top = 0.8

# Base (lower part)
base = (
    cq.Workplane("XY")
    .rect(x_base, y_base)
    .extrude(z_seam + 0.5)
    .edges("|Z")
    .fillet(r_base)
)

# Lid (upper part)
lid = (
    cq.Workplane("XY")
    .workplane(offset=z_seam)
    .rect(x_lid, y_lid)
    .extrude(z_total - z_seam)
    .edges("|Z")
    .fillet(r_lid)
    .edges(">Z")
    .fillet(r_top)
)

# Combine into a single solid
result = base.union(lid)
