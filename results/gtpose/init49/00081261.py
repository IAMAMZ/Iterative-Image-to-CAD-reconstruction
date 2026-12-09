import cadquery as cq

# Dimensions estimated from visual hull and photos:
# The part is a 3D-printed square box with a slip-on lid.
# Bounding box in XY is ~164 x 164.
lid_w = 163.5
lid_h = 48.0
base_w = 153.0
base_h = 82.0
total_h = lid_h + base_h  # ~130 units total height

# Lid features
rim_w = 8.0
rim_recess = 3.0

# Base body (lower section)
base = (
    cq.Workplane("XY")
    .box(base_w, base_w, base_h, centered=(True, True, False))
)

# Lid (upper section) sitting on top of the base, overhanging slightly
lid = (
    cq.Workplane("XY")
    .workplane(offset=base_h)
    .box(lid_w, lid_w, lid_h, centered=(True, True, False))
)

# Recess on top surface of the lid
top_recess = (
    cq.Workplane("XY")
    .workplane(offset=base_h + lid_h - rim_recess)
    .rect(lid_w - 2 * rim_w, lid_w - 2 * rim_w)
    .extrude(rim_recess + 1.0)
)

result = base.union(lid).cut(top_recess)
