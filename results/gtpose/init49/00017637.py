import cadquery as cq

# Overall dimensions
length = 126.0   # along X
width = 75.0     # along Y
height = 134.0   # along Z

# Wall thicknesses
t_arm = 27.0     # top and bottom arm thickness (Z)
t_spine = 26.0   # back spine thickness (X)

# Profile in XZ plane: spine at -X, opening towards +X, extruded along Y
pts = [
    (0.0, 0.0),
    (length, 0.0),
    (length, t_arm),
    (t_spine, t_arm),
    (t_spine, height - t_arm),
    (length, height - t_arm),
    (length, height),
    (0.0, height),
]

result = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(width)
)
