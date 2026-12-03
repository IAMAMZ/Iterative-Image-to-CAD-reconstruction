import cadquery as cq

# Main plate dimensions
plate_x = 36.0
plate_y = 36.0
thickness = 3.2

half_x = plate_x / 2.0  # 18.0
half_y = plate_y / 2.0  # 18.0

# Ear tab dimensions on opposite corners:
# Tab 1 at (+X, -Y): extends along Y = -half_y in +X
# Tab 2 at (-X, +Y): extends along Y = +half_y in -X
tab_extension = 2.15
tab_tip_width = 1.2
chamfer_y = 3.5

p1 = (half_x, half_y)
p2 = (half_x, -half_y + chamfer_y)
p3 = (half_x + tab_extension, -half_y + tab_tip_width)
p4 = (half_x + tab_extension, -half_y)
p5 = (-half_x, -half_y)
p6 = (-half_x, half_y - chamfer_y)
p7 = (-half_x - tab_extension, half_y - tab_tip_width)
p8 = (-half_x - tab_extension, half_y)

# Create the base plate
base = (
    cq.Workplane("XY")
    .polyline([p1, p2, p3, p4, p5, p6, p7, p8])
    .close()
    .extrude(thickness)
)

# Fillet the corners slightly for realistic 3D printed appearance
base = base.edges("|Z and (not (<X and <Y)) and (not (>X and >Y))").fillet(0.8)

# Center keyhole slot feature
# Large through-hole at Y = -2.5
# Narrow through-slot extending to Y = +4.5
hole_center_y = -2.5
slot_end_y = 4.5
large_radius = 4.0
small_radius = 2.25

# Through cut: large circle + narrow slot
large_hole = (
    cq.Workplane("XY")
    .workplane(offset=0)
    .moveTo(0, hole_center_y)
    .circle(large_radius)
    .extrude(thickness)
)

slot_through = (
    cq.Workplane("XY")
    .workplane(offset=0)
    .moveTo(0, (hole_center_y + slot_end_y) / 2.0)
    .rect(2 * small_radius, (slot_end_y - hole_center_y))
    .extrude(thickness)
)

slot_end_cyl = (
    cq.Workplane("XY")
    .workplane(offset=0)
    .moveTo(0, slot_end_y)
    .circle(small_radius)
    .extrude(thickness)
)

# Counterbore recess on top (depth 1.4 mm from top surface Z = thickness)
cb_depth = 1.4
cb_radius = large_radius  # same width as large hole

cb_slot = (
    cq.Workplane("XY")
    .workplane(offset=thickness - cb_depth)
    .moveTo(0, (hole_center_y + slot_end_y) / 2.0)
    .rect(2 * cb_radius, (slot_end_y - hole_center_y))
    .extrude(cb_depth)
)

cb_end_cyl = (
    cq.Workplane("XY")
    .workplane(offset=thickness - cb_depth)
    .moveTo(0, slot_end_y)
    .circle(cb_radius)
    .extrude(cb_depth)
)

# Combine cuts
result = (
    base
    .cut(large_hole)
    .cut(slot_through)
    .cut(slot_end_cyl)
    .cut(cb_slot)
    .cut(cb_end_cyl)
)
