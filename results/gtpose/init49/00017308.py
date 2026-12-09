import cadquery as cq

# Dimensions
L = 61.9       # Total length along X
W = 32.2       # Total width along Y
H = 24.5       # Total height along Z
t_base = 4.5   # Base plate thickness
R = 17.5       # Radius of the cradle cylindrical cut
wall_t = 3.45  # Wall thickness at the top of the uprights
x_outer = R + wall_t  # Outer position of upright wall (~20.95)
fillet_r = 2.5 # Fillet between uprights and base tabs
corner_r = 2.0 # Fillet on vertical corners of the base plate

# Base plate with rounded vertical corners
base = (
    cq.Workplane("XY")
    .box(L, W, t_base, centered=(True, True, False))
    .edges("|Z")
    .fillet(corner_r)
)

# Central upright block
block = (
    cq.Workplane("XY")
    .workplane(offset=t_base)
    .box(2 * x_outer, W, H - t_base, centered=(True, True, False))
)

# Combine base and uprights
part = base.union(block)

# Fillet the concave junctions between the upright outer walls and base tabs
part = part.edges(cq.selectors.NearestToPointSelector((x_outer, 0, t_base))).fillet(fillet_r)
part = part.edges(cq.selectors.NearestToPointSelector((-x_outer, 0, t_base))).fillet(fillet_r)

# Cut the cylindrical cradle trough along the Y axis
cutter = (
    cq.Workplane("XZ")
    .center(0, H)
    .circle(R)
    .extrude(2 * W, both=True)
)

result = part.cut(cutter)
