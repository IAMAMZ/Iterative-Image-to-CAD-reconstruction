import cadquery as cq

# 1. Base cylinder (knob body)
cyl = cq.Workplane("XY").circle(4.2).extrude(4.0)

# 2. Elevated arm connecting cylinder to arrow head
arm = (
    cq.Workplane("XY", origin=(0, 0, 1.8))
    .polyline([(-1.1, 3.0), (-1.1, 8.5), (1.1, 8.5), (1.1, 3.0)])
    .close()
    .extrude(2.2)
)

# 3. Arrow head pointer extending down to the base
arrow = (
    cq.Workplane("XY")
    .polyline([(-2.6, 8.5), (0.0, 12.2), (2.6, 8.5)])
    .close()
    .extrude(4.0)
)

# Combine main bodies
result = cyl.union(arm).union(arrow)

# 4. Central square shaft socket with small side notches
socket = (
    cq.Workplane("XY", origin=(0, 0, 1.0))
    .rect(1.8, 1.8)
    .extrude(3.1)
)
notch = (
    cq.Workplane("XY", origin=(0, 0, 2.5))
    .rect(2.6, 0.7)
    .extrude(1.6)
)
result = result.cut(socket).cut(notch)

# 5. Continuous groove along the arm into the triangular arrow recess
recess_pts = [
    (-0.6, 3.8),
    (-0.6, 9.0),
    (-1.6, 9.0),
    (0.0, 11.4),
    (1.6, 9.0),
    (0.6, 9.0),
    (0.6, 3.8),
]

recess = (
    cq.Workplane("XY", origin=(0, 0, 3.2))
    .polyline(recess_pts)
    .close()
    .extrude(1.0)
)

result = result.cut(recess)
