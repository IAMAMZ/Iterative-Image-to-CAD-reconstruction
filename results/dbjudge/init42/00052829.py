import cadquery as cq
import math

# Overall dimensions
length = 84.0
width = 18.0
z_back = 23.5
z_front = 4.5
x_back = -42.0
x_front = 41.5

# Profile points in XZ plane
# Part sits on the table at Z = 0
# Back face has an overhang (slopes down and forward)
# Front nose ramps up from the table
pts = [
    (-29.0, 0.0),    # back bottom on table
    (28.0, 0.0),     # front bottom ramp start
    (41.5, 2.0),     # front bottom ramp end
    (42.0, 3.25),    # front nose tip
    (41.5, 4.5),     # front top corner
    (-42.0, 23.5),   # back top corner
]

# Create the main wedge body
base = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(width / 2.0, both=True)
)

# Fillet the top-back corner and front nose
base = base.edges(cq.NearestToPointSelector((-42.0, 0, 23.5))).fillet(2.0)
base = base.edges(cq.NearestToPointSelector((42.0, 0, 3.25))).fillet(1.0)

# Parameters for top face transverse grip slots
dx = x_front - x_back
dz = z_back - z_front
theta_rad = math.atan2(dz, dx)
theta_deg = math.degrees(theta_rad)

slot_w = 1.0
slot_len = 14.0
box_h = 2.0
depth = 0.8
offset = box_h / 2.0 - depth

# Generate transverse grip slots along the sloped face
x_slots = [33.0 - i * 2.0 for i in range(34)]

cutters = cq.Workplane("XY")
for x in x_slots:
    z = z_front + (x_front - x) * dz / dx
    cx = x + offset * math.sin(theta_rad)
    cz = z + offset * math.cos(theta_rad)
    slot_box = (
        cq.Workplane("XY")
        .box(slot_w, slot_len, box_h)
        .rotate((0, 0, 0), (0, 1, 0), theta_deg)
        .translate((cx, 0, cz))
    )
    cutters = cutters.add(slot_box)

result = base.cut(cutters)
