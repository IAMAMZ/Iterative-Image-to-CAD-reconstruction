import cadquery as cq

# Dimensions
total_length = 82.0   # along Y
width = 44.0          # along X
wall_height = 29.0    # along Z
base_thickness = 5.5  # along Z
wall_y_outer = 29.0   # outer face of upright walls at Y = +/-29
cylinder_radius = 23.5
cylinder_z = 29.0     # bottom of trough at Z = 5.5

# Base plate with rounded corners
base = (
    cq.Workplane("XY")
    .box(width, total_length, base_thickness, centered=(True, True, False))
    .edges("|Z")
    .fillet(4.0)
)

# Central upright block
central = (
    cq.Workplane("XY", origin=(0, 0, base_thickness))
    .box(width, 2 * wall_y_outer, wall_height - base_thickness, centered=(True, True, False))
)
part = base.union(central)

# Fillet between wall outer face and base plate
part = (
    part.edges("|X")
    .filter(lambda e: abs(e.Center().z - base_thickness) < 0.2 and abs(abs(e.Center().y) - wall_y_outer) < 0.2)
    .fillet(3.5)
)

# Chamfer outer top edges of the walls
part = (
    part.edges("|X")
    .filter(lambda e: abs(e.Center().z - wall_height) < 0.2 and abs(abs(e.Center().y) - wall_y_outer) < 0.2)
    .chamfer(1.0)
)

# Cut the cylindrical trough
cylinder = (
    cq.Workplane("YZ", origin=(0, 0, cylinder_z))
    .circle(cylinder_radius)
    .extrude(width + 10, both=True)
)
part = part.cut(cylinder)

# Chamfer inner top edges of the trough
part = (
    part.edges("|X")
    .filter(lambda e: abs(e.Center().z - wall_height) < 0.2 and abs(abs(e.Center().y) - cylinder_radius) < 0.5)
    .chamfer(1.5)
)

result = part
