import cadquery as cq
import math

# Dimensions
length = 36.0       # X dimension
width = 30.0        # Y dimension
height = 2.4        # Overall thickness
corner_radius = 1.5 # Outer corner radius

rim_width = 1.2     # Outer rim width
pocket_depth = 0.6  # Depth of top recess
inner_radius = 0.8  # Inner pocket corner radius

hole_x = 13.0       # Hole distance from center along X
hole_dia = 3.2      # M3 clearance hole
nut_flat = 5.5      # M3 nut width across flats
nut_depth = 1.2     # Hex pocket depth

# Base plate with rounded corners
base = (
    cq.Workplane("XY")
    .box(length, width, height)
    .edges("|Z")
    .fillet(corner_radius)
)

# Recessed pocket inside the rim
inner_length = length - 2 * rim_width
inner_width = width - 2 * rim_width

pocket = (
    cq.Workplane("XY", origin=(0, 0, height / 2.0))
    .rect(inner_length, inner_width)
    .extrude(-pocket_depth)
    .edges("|Z")
    .fillet(inner_radius)
)

result = base.cut(pocket)

# Hexagon vertices with points along X and flats parallel to X
r = (nut_flat / 2.0) / math.cos(math.radians(30))
hex_pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)]

# Cut hex nut pockets into the recess floor
floor_z = height / 2.0 - pocket_depth
hex_cut = (
    cq.Workplane("XY", origin=(0, 0, floor_z))
    .pushPoints([(-hole_x, 0), (hole_x, 0)])
    .polyline(hex_pts)
    .close()
    .extrude(-nut_depth)
)

result = result.cut(hex_cut)

# Through holes
holes = (
    cq.Workplane("XY", origin=(0, 0, height / 2.0))
    .pushPoints([(-hole_x, 0), (hole_x, 0)])
    .circle(hole_dia / 2.0)
    .extrude(-height * 2)
)

result = result.cut(holes)
