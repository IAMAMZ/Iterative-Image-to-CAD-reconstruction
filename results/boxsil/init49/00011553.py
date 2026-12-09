import cadquery as cq
import math

# Dimensions
total_height = 100.0
d_flat = 29.0
r_in = d_flat / 2.0
r_out = r_in / math.cos(math.pi / 8.0)

# Octagon vertices with flat faces perpendicular to principal axes (+X, +Y, -X, -Y)
pts = [
    (
        r_out * math.cos(math.pi / 8.0 + i * math.pi / 4.0),
        r_out * math.sin(math.pi / 8.0 + i * math.pi / 4.0),
    )
    for i in range(8)
]

# Main octagonal prism
body = cq.Workplane("XY").polyline(pts).close().extrude(total_height)

# Bottom chamfer
body = body.edges("<Z").chamfer(1.5)

# Top chamfer
body = body.edges(">Z").chamfer(2.0)

# Top circular recess
recess_diam = 21.5
recess_depth = 2.0
body = (
    body.faces(">Z")
    .workplane()
    .circle(recess_diam / 2.0)
    .cutBlind(-recess_depth)
)

# Revolved retaining groove near bottom
groove_z = 13.5
groove_h = 2.5
groove_r_inner = r_in - 1.2

cutter = (
    cq.Workplane("XY", origin=(0, 0, groove_z - groove_h / 2.0))
    .circle(r_out + 5.0)
    .circle(groove_r_inner)
    .extrude(groove_h)
)

result = body.cut(cutter)
