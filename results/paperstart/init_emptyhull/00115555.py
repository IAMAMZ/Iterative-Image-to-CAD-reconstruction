import cadquery as cq

# Dimensions
plate_w = 93.7       # Width in Y
plate_l = 93.7       # Main body length in X
total_l = 102.8      # Total length in X including ear tabs
thickness = 9.5

hx = plate_l / 2.0   # 46.85
hy = plate_w / 2.0   # 46.85
tab_ext = total_l / 2.0  # 51.4

# Outer profile with tabs at (-X, +Y) and (+X, -Y)
pts = [
    (-hx, -hy),
    (-hx, hy - 12.0),
    (-tab_ext, hy),
    (hx, hy),
    (hx, -hy + 12.0),
    (tab_ext, -hy),
]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(thickness)
)

# Fillet vertical corners
result = result.edges("|Z").fillet(2.5)

# 1. Recessed pocket on top face (border rim ~4.5 mm wide, depth 1.0 mm)
pocket_size = 84.7
pocket_depth = 1.0
pocket = (
    cq.Workplane("XY", origin=(0, 0, thickness - pocket_depth))
    .rect(pocket_size, pocket_size)
    .extrude(pocket_depth + 1.0)
    .edges("|Z")
    .fillet(2.0)
)
result = result.cut(pocket)

# 2. Central circular through-hole
hole_r = 10.5
hole = (
    cq.Workplane("XY", origin=(0, 0, -1))
    .circle(hole_r)
    .extrude(thickness + 2)
)
result = result.cut(hole)

# Helper function to create slot cutters extending in +Y
def make_slot_cutter(r, y_end, depth):
    cyl = (
        cq.Workplane("XY", origin=(0, y_end - r, thickness - depth))
        .circle(r)
        .extrude(depth + 1.0)
    )
    box = (
        cq.Workplane("XY", origin=(0, (y_end - r) / 2.0, thickness - depth))
        .rect(2 * r, y_end - r)
        .extrude(depth + 1.0)
    )
    return cyl.union(box)

# 3. Through slot extending in +Y
through_slot = make_slot_cutter(r=6.0, y_end=15.0, depth=thickness + 1.0)
result = result.cut(through_slot)

# 4. Deep shelf / counterbore step (depth 5.5 mm)
shelf1 = make_slot_cutter(r=8.5, y_end=20.0, depth=5.5)
result = result.cut(shelf1)

# 5. Shallow shelf / counterbore step (depth 2.5 mm)
shelf2 = make_slot_cutter(r=11.0, y_end=24.0, depth=2.5)
result = result.cut(shelf2)
