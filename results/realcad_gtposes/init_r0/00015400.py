import math
import cadquery as cq

# Dimensions
R_out = 28.05  # Outer radius (total span = 56.1)
R_in = 22.5    # Inner arch radius
depth = 36.0   # Length along Y

# 5 outer facets of a regular decagon (k = 0 to 5, angles 0 to 180 deg)
pts = [
    (R_out * math.cos(math.radians(k * 36)), R_out * math.sin(math.radians(k * 36)))
    for k in range(6)
]

# Create outer faceted solid and cut the cylindrical inner arch
result = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(depth, both=True)
    .cut(
        cq.Workplane("XZ")
        .circle(R_in)
        .extrude(depth + 10, both=True)
    )
)
