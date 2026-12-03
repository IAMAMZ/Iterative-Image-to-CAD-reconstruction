import cadquery as cq

# Base plate: 40.0 mm wide (X), 95.7 mm long (Y), 8.0 mm thick (Z)
base = cq.Workplane("XY").box(40.0, 95.7, 8.0, centered=(True, True, False))

# Central block on top of base plate
block = (
    cq.Workplane("XY", origin=(0, 0, 8.0))
    .box(40.0, 65.0, 20.0, centered=(True, True, False))
)

# Union base and block
part = base.union(block)

# Fillet the re-entrant transitions where the wall outer faces meet the base tabs
part = (
    part.edges("|X")
    .edges(cq.selectors.BoxSelector((-25.0, -35.0, 7.5), (25.0, 35.0, 8.5)))
    .fillet(3.5)
)

# Cylindrical cutter for the cradle trough
# Axis along X, radius 30.0 mm, center at Y=0, Z=39.0 mm (trough bottom at Z=9.0 mm)
cutter = (
    cq.Workplane("YZ")
    .center(0, 39.0)
    .circle(30.0)
    .extrude(30.0, both=True)
)

# Cut the cradle
result = part.cut(cutter)
