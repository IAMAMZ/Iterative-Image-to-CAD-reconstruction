import cadquery as cq

# Dimensions
total_x = 60.0
total_y = 40.0
total_z = 99.4
wall_t = 9.5
tab_y = 8.0
tab_z = 14.0
hole_d = 4.2

# L-shaped profile for the main body
pts = [
    (0.0, tab_y),
    (0.0, total_y),
    (total_x, total_y),
    (total_x, total_y - wall_t),
    (wall_t, total_y - wall_t),
    (wall_t, tab_y),
]

main_body = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(total_z)
)

# Mounting tab at the bottom of the short leg
tab = (
    cq.Workplane("XY")
    .polyline([
        (0.0, 0.0),
        (0.0, tab_y),
        (wall_t, tab_y),
        (wall_t, 0.0),
    ])
    .close()
    .extrude(tab_z)
)

result = main_body.union(tab)

# Hole through the tab along X
hole = (
    cq.Workplane("YZ", origin=(0.0, tab_y / 2.0, tab_z / 2.0))
    .circle(hole_d / 2.0)
    .extrude(wall_t * 2.0, both=True)
)

result = result.cut(hole)
