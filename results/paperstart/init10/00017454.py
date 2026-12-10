import cadquery as cq

# Overall dimensions
total_length = 200.0   # along Y
width = 75.0           # along X
base_thickness = 16.0  # height of base plate
cradle_length = 132.0  # along Y (length of the upright block)
upright_height = 80.0  # total height to the top of uprights
trough_radius = 48.0   # radius of the semicircular cradle
trough_bottom_z = 24.0 # lowest point of the trough above table

# Base plate with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(width, total_length, base_thickness)
    .translate((0, 0, base_thickness / 2.0))
    .edges("|Z")
    .fillet(6.0)
)

# Central cradle block before cutout
cradle_h = upright_height - base_thickness
cradle = (
    cq.Workplane("XY")
    .box(width, cradle_length, cradle_h)
    .translate((0, 0, base_thickness + cradle_h / 2.0))
)

part = base.union(cradle)

# Cylindrical cutout along X
cyl_center_z = trough_bottom_z + trough_radius
cyl_cut = (
    cq.Workplane("YZ")
    .circle(trough_radius)
    .extrude(width + 20.0, both=True)
    .translate((0, 0, cyl_center_z))
)

# Cut the opening above the cylinder center to the top
slot_h = (upright_height + 10.0) - cyl_center_z
slot_cut = (
    cq.Workplane("XY")
    .box(width + 20.0, 2.0 * trough_radius, slot_h)
    .translate((0, 0, cyl_center_z + slot_h / 2.0))
)

result = part.cut(cyl_cut).cut(slot_cut)

# Fillet the top edges of the uprights
result = result.faces(">Z").edges("|X").fillet(2.0)
