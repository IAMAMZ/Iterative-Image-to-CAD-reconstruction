import cadquery as cq

# Dimensions based on photo analysis and bounding box
# Bounding box upper bound: 59.3 x 312.2 x 122.5
length = 312.0
width = 58.0
height = 54.0

# -Y end has an undercut (45-degree overhang)
# +Y end has a ramp sloping down to a blunt rounded nose
undercut_dx = 54.0   # 45 degree cut at -Y
ramp_length = 80.0   # length of ramp at +Y
nose_height = 10.0   # height of the blunt front nose

y_min = -length / 2.0  # -156.0
y_max = length / 2.0   # +156.0

# Create the 2D profile in the Y-Z plane
pts = [
    (y_min, height),
    (y_max - ramp_length, height),
    (y_max, nose_height),
    (y_max, 0.0),
    (y_min + undercut_dx, 0.0)
]

# Extrude the profile along X centered at 0
profile = (
    cq.Workplane("YZ")
    .polyline(pts)
    .close()
    .extrude(width / 2.0, both=True)
)

# Apply fillets to the transverse edges
result = profile.edges("|X").fillet(3.0)
