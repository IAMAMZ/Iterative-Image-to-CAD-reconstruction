import cadquery as cq
import math

# Main dimensions
W = 29.0       # Arm width
L1 = 52.0      # Arm 1 length along -Y
L2 = 71.0      # Arm 2 length at 45 degrees
thickness = 9.5
fillet_r = 4.5

# 2D profile vertices (counter-clockwise in XY plane)
sqrt2 = math.sqrt(2)
p1 = (-W / 2, -L1)
p2 = (W / 2, -L1)
p3 = (W / 2, W / 2 * (1 - sqrt2))
p4 = ((L2 + W / 2) / sqrt2, (L2 - W / 2) / sqrt2)
p5 = ((L2 - W / 2) / sqrt2, (L2 + W / 2) / sqrt2)
p6 = (-W / 2, W / 2 * (sqrt2 - 1))

pts = [p1, p2, p3, p4, p5, p6]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(thickness)
    .edges("|Z")
    .fillet(fillet_r)
)
