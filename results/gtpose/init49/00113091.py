import cadquery as cq

# Dimensions
hub_radius = 5.7
hub_height = 5.6

arm_width = 2.6
arm_z_bottom = 3.0
arm_z_top = 4.4
arm_thickness = arm_z_top - arm_z_bottom  # 1.4

head_base_x = 10.2
head_tip_x = 15.4
head_width = 6.0
head_z_bottom = 1.8
head_height = hub_height - head_z_bottom  # 3.8

# Square hole rotated 45 degrees (diagonal = 2.9)
d = 1.45

# 1. Hub
hub = cq.Workplane("XY").circle(hub_radius).extrude(hub_height)

# 2. Arm (extends into both hub and head for a robust boolean union)
arm = (
    cq.Workplane("XY", origin=(0, 0, arm_z_bottom))
    .polyline(
        [
            (0, -arm_width / 2),
            (0, arm_width / 2),
            (head_base_x + 1.0, arm_width / 2),
            (head_base_x + 1.0, -arm_width / 2),
        ]
    )
    .close()
    .extrude(arm_thickness)
)

# 3. Arrowhead
head = (
    cq.Workplane("XY", origin=(0, 0, head_z_bottom))
    .polyline(
        [
            (head_base_x, -head_width / 2),
            (head_base_x, head_width / 2),
            (head_tip_x, 0),
        ]
    )
    .close()
    .extrude(head_height)
)

# 4. Central diamond-oriented square hole
hole = (
    cq.Workplane("XY", origin=(0, 0, -1))
    .polyline([(d, 0), (0, d), (-d, 0), (0, -d)])
    .close()
    .extrude(hub_height + 2)
)

# Final solid
result = hub.union(arm).union(head).cut(hole)
