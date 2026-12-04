import cadquery as cq
import math

# Overall dimensions
L = 42.8   # Length along X
W = 21.0   # Flat-to-flat width of octagonal lobes
c = W / (2.0 + math.sqrt(2.0))  # Chamfer distance for regular octagon

# Centers of the three lobes in YZ plane
y_ear = (54.2 - W) / 2.0        # 16.6
z_bot = W / 2.0                 # 10.5
z_ear = 54.2 - W / 2.0          # 43.7

def make_octagonal_prism(y, z):
    return (
        cq.Workplane("YZ", origin=(-L / 2.0, 0, 0))
        .center(y, z)
        .rect(W, W)
        .extrude(L)
        .edges("|X")
        .chamfer(c)
    )

# Create the three main lobes
oct_bot = make_octagonal_prism(0.0, z_bot)
oct_left = make_octagonal_prism(-y_ear, z_ear)
oct_right = make_octagonal_prism(y_ear, z_ear)

# Connecting web between the three lobes
web_pts = [
    (0.0, 27.5),
    (3.0, 27.5),
    (14.0, 41.0),
    (15.5, 26.0),
    (7.0, 10.5),
    (-7.0, 10.5),
    (-15.5, 26.0),
    (-14.0, 41.0),
    (-3.0, 27.5),
]

web = (
    cq.Workplane("YZ", origin=(-L / 2.0, 0, 0))
    .polyline(web_pts)
    .close()
    .extrude(L)
)

# Slots on top of the two ears
slot_len = 26.0
slot_w = 4.5
slot_depth = 1.5

slot_left = (
    cq.Workplane("XY", origin=(0, -y_ear, 54.2))
    .slot2D(slot_len, slot_w, 0)
    .extrude(-slot_depth)
)

slot_right = (
    cq.Workplane("XY", origin=(0, y_ear, 54.2))
    .slot2D(slot_len, slot_w, 0)
    .extrude(-slot_depth)
)

# Combine all components into the final solid
result = (
    oct_bot
    .union(oct_left)
    .union(oct_right)
    .union(web)
    .cut(slot_left)
    .cut(slot_right)
)
