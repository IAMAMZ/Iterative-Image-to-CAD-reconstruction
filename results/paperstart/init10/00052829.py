import cadquery as cq

# Dimensions based on photos and silhouette bounding box (58.0 x 23.9 x 30.2)
length = 56.0
height = 17.5
width = 11.0

# 2D profile coordinates in the XZ plane:
# - Bottom face rests on table (Z = 0)
# - Right end (+X) has an overhang slanted at ~58 degrees
# - Left end (-X) has a bottom chamfer, vertical mid-section, and rounded top corner
x_max = length / 2.0        # 28.0
x_min = -length / 2.0       # -28.0

dx_right = 11.0             # horizontal run of right overhang
dx_left = 8.0               # horizontal run of left bottom chamfer
z_chamfer = 7.0             # height where left chamfer meets vertical face

pts = [
    (x_min + dx_left, 0.0), # Bottom-left start of flat base
    (x_max - dx_right, 0.0),# Bottom-right end of flat base
    (x_max, height),        # Top-right acute tip
    (x_min, height),        # Top-left corner
    (x_min, z_chamfer),     # Left vertical/chamfer transition
]

# Extrude the profile symmetrically along Y
result = (
    cq.Workplane("XZ", origin=(0, width / 2.0, 0))
    .polyline(pts)
    .close()
    .extrude(width)
)

# Apply fillets to corner edges parallel to Y
result = result.edges(cq.NearestToPointSelector((x_min, 0, height))).fillet(3.0)
result = result.edges(cq.NearestToPointSelector((x_max, 0, height))).fillet(0.8)
result = result.edges(cq.NearestToPointSelector((x_max - dx_right, 0, 0.0))).fillet(0.8)
result = result.edges(cq.NearestToPointSelector((x_min + dx_left, 0, 0.0))).fillet(1.0)
