import cadquery as cq
import math

# Dimensions
height = 2550.0
diameter = 820.0
groove_z = 350.0
groove_h = 35.0
groove_depth = 22.0
recess_diam = 650.0
recess_depth = 30.0
chamfer_top = 22.0
chamfer_bottom = 12.0

# Main octagonal prism
part = cq.Workplane("XY").polygon(8, diameter).extrude(height)

# Chamfer top and bottom outer edges
part = part.faces(">Z").chamfer(chamfer_top)
part = part.faces("<Z").chamfer(chamfer_bottom)

# Circular recess on top face
recess = (
    cq.Workplane("XY", origin=(0, 0, height - recess_depth))
    .circle(recess_diam / 2.0)
    .extrude(recess_depth + 1.0)
)
part = part.cut(recess)

# Octagonal groove near base
groove_diam = diameter - 2.0 * groove_depth / math.cos(math.pi / 8.0)
cutter_box = (
    cq.Workplane("XY", origin=(0, 0, groove_z))
    .rect(diameter * 2.0, diameter * 2.0)
    .extrude(groove_h)
)
cutter_inner = (
    cq.Workplane("XY", origin=(0, 0, groove_z - 1.0))
    .polygon(8, groove_diam)
    .extrude(groove_h + 2.0)
)
cutter = cutter_box.cut(cutter_inner)
part = part.cut(cutter)

# Rotate so flats are perpendicular to X and Y axes
result = part.rotate((0, 0, 0), (0, 0, 1), 22.5)
