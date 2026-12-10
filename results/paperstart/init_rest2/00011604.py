import cadquery as cq

# Dimensions
length = 58.0
width = 23.9
height = 40.3
plateau_length = 14.5
front_height = 6.5
corner_radius = 3.5

# Side profile on XZ plane
profile = (
    cq.Workplane("XZ")
    .moveTo(length / 2.0, 0.0)
    .lineTo(length / 2.0, height)
    .lineTo(length / 2.0 - plateau_length, height)
    .lineTo(-length / 2.0, front_height)
    .lineTo(-length / 2.0, 0.0)
    .close()
)

# Extrude symmetrically across Y
wedge = profile.extrude(width / 2.0, both=True)

# Fillet vertical corners
result = wedge.edges("|Z").fillet(corner_radius)
