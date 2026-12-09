import cadquery as cq

# Dimensions
length = 25.0
width = 25.0
height_back = 15.0
block_length = 6.5
step_height = 5.5
height_ramp_top = height_back - step_height  # 9.5
height_front = 2.5

x_back = -length / 2.0
x_step = x_back + block_length
x_front = length / 2.0

# 2D Profile in XZ plane
pts = [
    (x_back, 0.0),
    (x_back, height_back),
    (x_step, height_back),
    (x_step, height_ramp_top),
    (x_front, height_front),
    (x_front, 0.0),
]

# Create extrusion along Y
base = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(width / 2.0, both=True)
)

# Fillet vertical corners and top edges of the raised block
base = base.edges("|Z").fillet(1.2)
base = base.edges(">Z").fillet(0.6)

# Rotate by 45 degrees to match the coordinate frame
result = base.rotate((0, 0, 0), (0, 0, 1), 45)
