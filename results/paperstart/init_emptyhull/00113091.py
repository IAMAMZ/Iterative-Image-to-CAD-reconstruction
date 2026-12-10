import cadquery as cq

# Bounding box targets: ~ 58.8 x 91.0 x 26.6
cyl_r = 58.8 / 2.0  # 29.4
total_height = 26.6

# 1. Cylindrical hub
cyl = cq.Workplane("XY").circle(cyl_r).extrude(total_height)

# 2. Arm connecting hub to pointer head
arm_w = 14.0
arm_z_bot = 14.6
arm_z_top = 21.6
arm_thickness = arm_z_top - arm_z_bot
y_shoulder = 44.0

arm = (
    cq.Workplane("XY", origin=(0, y_shoulder / 2.0, arm_z_bot))
    .rect(arm_w, y_shoulder)
    .extrude(arm_thickness)
)

# 3. Triangular arrow pointer head
arrow_h = total_height - arm_z_bot
arrow_pts = [
    (-14.5, y_shoulder),
    (0.0, 61.9),
    (14.5, y_shoulder),
]

arrow = (
    cq.Workplane("XY", origin=(0, 0, arm_z_bot))
    .polyline(arrow_pts)
    .close()
    .extrude(arrow_h)
    .edges("|Z")
    .fillet(0.6)
)

# 4. Union the body components
body = cyl.union(arm).union(arrow)

# 5. Center square drive socket hole
hole = (
    cq.Workplane("XY", origin=(0, 0, total_height - 18.0))
    .rect(11.0, 11.0)
    .extrude(18.0)
    .edges("|Z")
    .fillet(1.2)
)

result = body.cut(hole)
