import cadquery as cq

# Dimensions
width = 30.0        # X dimension
length = 73.0       # Y dimension
height = 74.0       # Z dimension (tall end)
corner_radius = 4.0 # Vertical edge fillet radius

top_flat_len = 22.0 # Length of the top horizontal section along Y
front_height = 14.0 # Height of the front vertical face

y_back = length / 2.0        # +36.5
y_front = -length / 2.0      # -36.5
y_slope = y_back - top_flat_len # +14.5

# Step 1: Base rounded rectangular prism
base = (
    cq.Workplane("XY")
    .rect(width, length)
    .extrude(height)
    .edges("|Z")
    .fillet(corner_radius)
)

# Step 2: Cut away the material above the ramp in the YZ plane
# In "YZ" workplane: local x = Y, local y = Z, extrudes along +X
cut_pts = [
    (y_slope, height),
    (y_front, front_height),
    (y_front - 10.0, front_height),
    (y_front - 10.0, height + 10.0),
    (y_slope, height + 10.0),
]

cutter = (
    cq.Workplane("YZ")
    .polyline(cut_pts)
    .close()
    .extrude(width * 2.0, both=True)
)

result = base.cut(cutter)
