import cadquery as cq
import math

# Overall dimensions
height = 60.5
outer_flat_radius = 11.0  # across-flats width = 22.0
inner_hex_flat_radius = 6.0  # across-flats width = 12.0

# Octagonal outer profile (flats aligned with coordinate axes)
r_oct = outer_flat_radius / math.cos(math.radians(22.5))
oct_pts = [
    (
        r_oct * math.cos(math.radians(22.5 + 45 * i)),
        r_oct * math.sin(math.radians(22.5 + 45 * i)),
    )
    for i in range(8)
]

# Hexagonal inner hole profile (flats aligned with +/- Y)
r_hex = inner_hex_flat_radius / math.cos(math.radians(30))
hex_pts = [
    (
        r_hex * math.cos(math.radians(60 * i)),
        r_hex * math.sin(math.radians(60 * i)),
    )
    for i in range(6)
]

# Create main octagonal body
body = (
    cq.Workplane("XY")
    .polyline(oct_pts)
    .close()
    .extrude(height)
)

# Top and bottom chamfers
body = body.faces(">Z").chamfer(1.5)
body = body.faces("<Z").chamfer(0.8)

# Through hexagonal hole
hole = (
    cq.Workplane("XY")
    .polyline(hex_pts)
    .close()
    .extrude(height)
)
body = body.cut(hole)

# Annular groove near the base
groove_z = 8.5
groove_width = 2.5
groove_inner_radius = 10.0

groove = (
    cq.Workplane("XY", origin=(0, 0, groove_z))
    .circle(20.0)
    .circle(groove_inner_radius)
    .extrude(groove_width)
)
result = body.cut(groove)
