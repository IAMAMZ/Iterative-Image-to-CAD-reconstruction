import cadquery as cq

# Dimensions
total_length = 61.0
total_width = 38.0
total_height = 21.0
base_thickness = 6.5
wall_thickness = 8.0

slot_width = 8.5
slot_length = 25.0
chamfer_x = 17.0
chamfer_y = 8.0

# Key positions
y_half = total_width / 2.0
slot_y = slot_width / 2.0
front_x = total_length
chamfer_start_x = total_length - chamfer_x
slot_end_x = total_length - slot_length
front_y = y_half - chamfer_y

# 2D profile of the slotted base plate
pts = [
    (0.0, -y_half),
    (chamfer_start_x, -y_half),
    (front_x, -front_y),
    (front_x, -slot_y),
    (slot_end_x, -slot_y),
    (slot_end_x, slot_y),
    (front_x, slot_y),
    (front_x, front_y),
    (chamfer_start_x, y_half),
    (0.0, y_half),
]

base = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(base_thickness)
)

wall = (
    cq.Workplane("XY")
    .box(wall_thickness, total_width, total_height)
    .translate((wall_thickness / 2.0, 0.0, total_height / 2.0))
)

result = base.union(wall)
