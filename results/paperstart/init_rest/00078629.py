import cadquery as cq

# 50 mm calibration cube rotated 45 degrees so that its corner faces the camera (+X)
result = (
    cq.Workplane("XY")
    .box(50, 50, 50)
    .rotate((0, 0, 0), (0, 0, 1), 45)
)
