import cadquery as cq

# Outer dimensions (cylinder oriented along X axis)
diameter = 74.0
radius = diameter / 2.0  # 37.0
length = 33.0
chamfer_size = 2.5

# Bore and keyway dimensions
bore_radius = 6.0
key_width = 4.0
key_depth = 2.0  # depth into the hub beyond bore

# Main cylinder body extruded along X, centered at origin
# In YZ workplane: local x = +Y, local y = +Z, extrudes along +X
cylinder = (
    cq.Workplane("YZ")
    .circle(radius)
    .extrude(length / 2.0, both=True)
)

# Chamfer outer circular rims
body = cylinder.edges().chamfer(chamfer_size)

# Central shaft bore
bore = (
    cq.Workplane("YZ")
    .circle(bore_radius)
    .extrude(length + 10.0, both=True)
)

# Keyway at the bottom (-Z direction, which is local -y on YZ plane)
# Keyway extends 2.0 mm into the hub beyond the 6.0 mm bore radius
keyway = (
    cq.Workplane("YZ")
    .center(0, -6.0)
    .rect(key_width, 4.0)
    .extrude(length + 10.0, both=True)
)

result = body.cut(bore).cut(keyway)
