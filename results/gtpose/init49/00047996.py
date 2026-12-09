import cadquery as cq

# Main column and ridge base box: 48.0 x 27.0 x 76.0
body = cq.Workplane("XY").box(48.0, 27.0, 76.0, centered=(False, False, False))

# Cut lower deck from X=11.5 to 48.0, Z=67.5 to 76.0
cut_box = (
    cq.Workplane("XY", origin=(11.5, -2.0, 67.5))
    .box(40.0, 31.0, 10.0, centered=(False, False, False))
)
body = body.cut(cut_box)

# Fillet vertical corners of the main body
body = body.edges("|Z and <X").fillet(2.5)
body = body.edges("|Z and >X").fillet(2.5)

# Mounting tab / flange profile at Z in [0, 8.5]
tab_pts = [
    (34.0, 27.0),
    (41.0, 39.5),
    (53.5, 39.5),
    (53.5, 26.5),
    (68.1, 26.5),
    (68.1, 14.5),
    (53.5, 14.5),
    (53.5, 9.5),
    (46.0, 9.5),
    (46.0, 27.0),
]

tab = (
    cq.Workplane("XY")
    .polyline(tab_pts)
    .close()
    .extrude(8.5)
)

# Fillet vertical corners of the tab
try:
    tab = tab.edges("|Z and >X").fillet(2.0)
except Exception:
    pass

try:
    tab = tab.edges("|Z and >Y").fillet(2.5)
except Exception:
    pass

# Combine main body and mounting tab
result = body.union(tab)

# Fillet top ridge edges
try:
    result = result.faces(">Z").fillet(1.2)
except Exception:
    pass

# Fillet outer deck edge
try:
    result = result.edges(cq.NearestToPointSelector((48.0, 13.5, 67.5))).fillet(1.2)
except Exception:
    pass

# Fillet tongue tip top edge
try:
    result = result.edges(cq.NearestToPointSelector((68.1, 20.5, 8.5))).fillet(1.0)
except Exception:
    pass
