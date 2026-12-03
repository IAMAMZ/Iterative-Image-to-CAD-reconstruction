import cadquery as cq

# Dimensions
height = 100.0
top_length = 75.0
bottom_length = 50.0
top_thickness = 28.0
bottom_thickness = 14.0
spine_thickness = 20.0
width = 32.0

# 2D profile points in XZ plane:
# Spine back is at x = spine_thickness, spine inner face is at x = 0.
# Arms extend towards -X.
pts = [
    (spine_thickness, 0),
    (spine_thickness, height),
    (spine_thickness - top_length, height),
    (spine_thickness - top_length, height - top_thickness),
    (0, height - top_thickness),
    (0, bottom_thickness),
    (spine_thickness - bottom_length, bottom_thickness),
    (spine_thickness - bottom_length, 0),
]

result = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(width)
    .translate((0, width / 2.0, 0))
    .rotate((0, 0, 0), (0, 0, 1), -45)
)
