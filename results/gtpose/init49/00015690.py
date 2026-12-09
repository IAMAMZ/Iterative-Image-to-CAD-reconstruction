import cadquery as cq

# Dimensions
total_width = 73.0       # X dimension
total_depth = 66.0       # Y dimension (main body)
height = 118.0           # Z dimension
wall_thickness = 7.5     # Wall thickness of channel

# Half dimensions for centering
hx = total_width / 2.0   # 36.5
hy = total_depth / 2.0   # 33.0
ix = hx - wall_thickness # 29.0
iy_back = hy - wall_thickness # 25.5

# Define U-channel profile on XY plane
pts = [
    (ix, -hy),
    (ix, iy_back),
    (-ix, iy_back),
    (-ix, -hy),
    (-hx, -hy),
    (-hx, hy),
    (hx, hy),
    (hx, -hy)
]

# Create main extruded U-channel
base = cq.Workplane("XY").polyline(pts).close().extrude(height)

# Chamfer outer back corners
base = (
    base
    .edges(cq.NearestToPointSelector((hx, hy, height / 2.0)))
    .chamfer(4.0)
    .edges(cq.NearestToPointSelector((-hx, hy, height / 2.0)))
    .chamfer(4.0)
)

# Fillet inner back corners
base = (
    base
    .edges(cq.NearestToPointSelector((ix, iy_back, height / 2.0)))
    .fillet(1.5)
    .edges(cq.NearestToPointSelector((-ix, iy_back, height / 2.0)))
    .fillet(1.5)
)

# Fillet outer front corners of the legs
base = (
    base
    .edges(cq.NearestToPointSelector((hx, -hy, height / 2.0)))
    .fillet(1.5)
    .edges(cq.NearestToPointSelector((-hx, -hy, height / 2.0)))
    .fillet(1.5)
)

# Fillet inner front corners of the legs
base = (
    base
    .edges(cq.NearestToPointSelector((ix, -hy, height / 2.0)))
    .fillet(1.0)
    .edges(cq.NearestToPointSelector((-ix, -hy, height / 2.0)))
    .fillet(1.0)
)

# Add snap tab on the top-center of the back wall
# Profile in YZ plane extruded along X
tab_half_width = 8.0
tab_proj = 2.5
tab_pts = [
    (hy, height),
    (hy + tab_proj, height),
    (hy + tab_proj, height - 3.0),
    (hy, height - 6.0)
]

tab = (
    cq.Workplane("YZ")
    .polyline(tab_pts)
    .close()
    .extrude(tab_half_width, both=True)
)

part = base.union(tab)

# Cut slot through back wall just below the tab
slot = (
    cq.Workplane("XZ", origin=(0, hy, height - 4.5))
    .rect(12.0, 2.5)
    .extrude(wall_thickness + 2.0)
)

part = part.cut(slot)

# Recessed textured panel area on the back wall
recess_width = 58.0
recess_height = 100.0
recess_z = 59.0

recess = (
    cq.Workplane("XZ", origin=(0, hy, recess_z))
    .rect(recess_width, recess_height)
    .extrude(0.4)
)

result = part.cut(recess)
