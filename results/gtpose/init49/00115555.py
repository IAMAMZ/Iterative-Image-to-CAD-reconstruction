import cadquery as cq

# Dimensions
L = 26.5  # Base square size
half = L / 2.0  # 13.25
T = 2.8  # Plate thickness

# Plate outline with two diagonally opposite ears at (-X, +Y) and (+X, -Y)
pts = [
    (half, 0.0),
    (half, half),  # Plain corner (+X, +Y)
    (-6.0, half),
    (-14.75, 14.9),  # Ear tip (-X, +Y)
    (-half, 6.0),
    (-half, -half),  # Plain corner (-X, -Y)
    (6.0, -half),
    (14.75, -14.9),  # Ear tip (+X, -Y)
    (half, -6.0),
]

# Base plate extruded and vertical edges filleted
plate = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(T)
    .edges("|Z")
    .fillet(1.0)
)

# Central large clearance through-hole (at -Y)
large_hole = (
    cq.Workplane("XY")
    .center(0.0, -2.8)
    .circle(4.25)
    .extrude(T)
)
plate = plate.cut(large_hole)

# Central narrow through-slot extending towards +Y
slot_through = (
    cq.Workplane("XY")
    .moveTo(-2.2, -2.8)
    .lineTo(-2.2, 3.0)
    .threePointArc((0.0, 5.2), (2.2, 3.0))
    .lineTo(2.2, -2.8)
    .close()
    .extrude(T)
)
plate = plate.cut(slot_through)

# Countersink / lead-in ramp for the slot
w1 = (
    cq.Workplane("XY", origin=(0.0, 0.0, 0.8))
    .moveTo(-2.2, -2.8)
    .lineTo(-2.2, 3.0)
    .threePointArc((0.0, 5.2), (2.2, 3.0))
    .lineTo(2.2, -2.8)
    .close()
)

countersink = (
    w1.workplane(offset=T - 0.8)
    .moveTo(-4.25, -2.8)
    .lineTo(-4.25, 3.0)
    .threePointArc((0.0, 7.25), (4.25, 3.0))
    .lineTo(4.25, -2.8)
    .close()
    .loft(combine=False)
)
plate = plate.cut(countersink)

result = plate
