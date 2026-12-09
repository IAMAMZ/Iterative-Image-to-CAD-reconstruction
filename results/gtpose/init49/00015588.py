import cadquery as cq

# Dimensions
length = 74.7
height = 35.0
thickness = 5.0
fillet_r = 3.0

# Hole dimensions (M4 countersunk screw)
hole_d = 4.0
csk_d = 8.0
csk_angle = 90.0
hole_z = height / 2.0  # 17.5

# 1. Base plate: centered at X=0, sitting on Z=0, thickness along Y [-2.5, 2.5]
# Workplane "XZ" has local x = +X, local y = +Z, extrudes towards -Y.
base = (
    cq.Workplane("XZ", origin=(0, thickness / 2.0, height / 2.0))
    .rect(length, height)
    .extrude(thickness)
)

# 2. Fillet the 4 corner edges parallel to Y
filleted = base.edges("|Y").fillet(fillet_r)

# 3. 45-degree top bevel (French cleat style slope):
# Slopes from the top of the back face (Y = -2.5, Z = 35) down to (Y = +2.5, Z = 30)
cut_poly = [
    (-thickness / 2.0, height),
    (thickness / 2.0, height - thickness),
    (thickness / 2.0 + 5.0, height - thickness),
    (thickness / 2.0 + 5.0, height + 5.0),
    (-thickness / 2.0 - 5.0, height + 5.0),
    (-thickness / 2.0 - 5.0, height),
]

cutter = (
    cq.Workplane("YZ", origin=(-length, 0, 0))
    .polyline(cut_poly)
    .close()
    .extrude(2 * length)
)

beveled = filleted.cut(cutter.val())

# 4. Central countersunk hole on the front face (+Y)
result = (
    beveled
    .faces(">Y")
    .workplane(centerOption="ProjectedOrigin")
    .moveTo(0, hole_z)
    .cskHole(hole_d, csk_d, csk_angle)
)
