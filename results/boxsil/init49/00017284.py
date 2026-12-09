import cadquery as cq

# Main cube body
cube = (
    cq.Workplane("XY")
    .polyline([(0, 0), (38.0, 0), (38.0, 38.0), (0, 38.0)])
    .close()
    .extrude(56.0)
)

# Attached ramp (stepped wedge)
ramp = (
    cq.Workplane("YZ", origin=(-30.0, 0, 0))
    .polyline([(0, 0), (0, 28.0), (18.0, 28.0), (69.3, 0)])
    .close()
    .extrude(30.0)
)

result = cube.union(ramp)
