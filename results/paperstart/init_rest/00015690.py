import cadquery as cq

# True dimensions:
# U-channel standing vertically
height = 52.0
leg_length = 50.0
outer_width = 36.0
wall_thickness = 3.5

half_y = outer_width / 2.0
inner_half_y = half_y - wall_thickness

# Build 2D U-channel profile with fillets directly incorporated
profile = (
    cq.Workplane("XY")
    .moveTo(leg_length, half_y)
    .lineTo(0.0, half_y)
    .lineTo(0.0, -half_y)
    .lineTo(leg_length, -half_y)
    .lineTo(leg_length, -inner_half_y)
    .lineTo(wall_thickness, -inner_half_y)
    .lineTo(wall_thickness, inner_half_y)
    .lineTo(leg_length, inner_half_y)
    .close()
)

base = profile.extrude(height)

# Fillet vertical edges safely:
# Outer corners between web and legs
base = base.edges("|Z and <X").fillet(1.5)

# Tips of legs
base = base.edges("|Z and >X").fillet(0.6)

# Recessed textured panels on the 3 exterior faces
recess_depth = 0.5
border = 3.0

# Web recess (face at X = 0)
cutter_web = (
    cq.Workplane("YZ", origin=(-0.1, 0, height / 2.0))
    .rect(outer_width - 2.0 * border, height - 2.0 * border)
    .extrude(recess_depth + 0.1)
)

# Leg 1 recess (Y = -half_y)
cutter_leg1 = (
    cq.Workplane("XZ", origin=(leg_length / 2.0 + border / 2.0, -half_y + recess_depth, height / 2.0))
    .rect(leg_length - border, height - 2.0 * border)
    .extrude(recess_depth + 0.1)
)

# Leg 2 recess (Y = +half_y)
cutter_leg2 = (
    cq.Workplane("XZ", origin=(leg_length / 2.0 + border / 2.0, half_y - recess_depth, height / 2.0))
    .rect(leg_length - border, height - 2.0 * border)
    .extrude(-(recess_depth + 0.1))
)

result = base.cut(cutter_web).cut(cutter_leg1).cut(cutter_leg2)

# Small catch tabs / lips near the top rim
# Back web tab
tab_web = (
    cq.Workplane("XZ", origin=(0, 0, height))
    .polyline([(0.0, 0.0), (-1.2, 0.0), (-1.2, -2.5), (0.0, -5.0)])
    .close()
    .extrude(5.0, both=True)
)

# Side tabs near top rim
tab_leg1 = (
    cq.Workplane("YZ", origin=(22.0, -half_y, height))
    .polyline([(0.0, 0.0), (-0.8, 0.0), (-0.8, -1.8), (0.0, -3.5)])
    .close()
    .extrude(6.0)
)

tab_leg2 = (
    cq.Workplane("YZ", origin=(22.0, half_y, height))
    .polyline([(0.0, 0.0), (0.8, 0.0), (0.8, -1.8), (0.0, -3.5)])
    .close()
    .extrude(6.0)
)

result = result.union(tab_web).union(tab_leg1).union(tab_leg2)
