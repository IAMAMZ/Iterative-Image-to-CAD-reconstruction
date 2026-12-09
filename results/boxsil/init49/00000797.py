import cadquery as cq

# Overall bounding box dimensions
total_x = 21.4
total_y = 16.4
total_z = 29.0
thickness = 3.8

# Tab dimensions at +X end of the bracket
tab_length = 3.4
tab_height = 5.4
tab_thickness = 2.0
hole_dia = 2.2

main_x = total_x - tab_length

# Create the main L-bracket profile in XY plane
pts = [
    (0, 0),
    (main_x, 0),
    (main_x, thickness),
    (thickness, thickness),
    (thickness, total_y),
    (0, total_y),
]

base = cq.Workplane("XY").polyline(pts).close().extrude(total_z)

# Add the mounting tab extending along +X from the bottom of the outer wall
tab_pts = [
    (main_x, 0),
    (total_x, 0),
    (total_x, tab_thickness),
    (main_x, tab_thickness),
]
tab = cq.Workplane("XY").polyline(tab_pts).close().extrude(tab_height)
body = base.union(tab)

# Fillet the top-outer edge of the tab
body = body.edges(
    cq.NearestToPointSelector((total_x, tab_thickness / 2, tab_height))
).fillet(1.0)

# Cut the through-hole in the tab along Y
hole_center_x = main_x + tab_length / 2
hole_center_z = tab_height / 2
hole_cutter = (
    cq.Workplane("XZ", origin=(0, -1, 0))
    .moveTo(hole_center_x, hole_center_z)
    .circle(hole_dia / 2)
    .extrude(-(tab_thickness + 2))
)
body = body.cut(hole_cutter)

# Center the part at origin
result = body.translate((-total_x / 2, -total_y / 2, -total_z / 2))
