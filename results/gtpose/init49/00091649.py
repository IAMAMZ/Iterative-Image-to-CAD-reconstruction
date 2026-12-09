import cadquery as cq
import math

# Overall dimensions
H = 9.0            # Plate thickness
d = 40.0           # Hole center distance from origin (total spacing = 80mm)
R1 = 28.0          # Central body outer radius
R2 = 13.5          # Ear outer radius
D_center = 36.0    # Central through bore diameter
D_bolt = 8.0       # Bolt hole diameter
AF_hex = 13.0      # Hex pocket across flats (for M8 nut)
H_hex = 4.5        # Hex pocket depth
D_cb = 13.5        # Counterbore diameter (for M8 socket head)
H_cb = 4.5         # Counterbore depth
theta = 25.0       # Alignment rotation angle in XY plane

# Tangency calculations for outer contour connecting central circle to ear circles
sin_a = (R1 - R2) / d
cos_a = math.sqrt(1.0 - sin_a**2)

# Tangency points
T1_top = (R1 * sin_a, R1 * cos_a)
T2_top = (d + R2 * sin_a, R2 * cos_a)
T2_bot = (d + R2 * sin_a, -R2 * cos_a)
T1_bot = (R1 * sin_a, -R1 * cos_a)

T4_bot = (-R1 * sin_a, -R1 * cos_a)
T3_bot = (-d - R2 * sin_a, -R2 * cos_a)
T3_top = (-d - R2 * sin_a, R2 * cos_a)
T4_top = (-R1 * sin_a, R1 * cos_a)

# 1. Base plate solid
base = (
    cq.Workplane("XY")
    .moveTo(T4_top[0], T4_top[1])
    .threePointArc((0, R1), T1_top)
    .lineTo(T2_top[0], T2_top[1])
    .threePointArc((d + R2, 0), T2_bot)
    .lineTo(T1_bot[0], T1_bot[1])
    .threePointArc((0, -R1), T4_bot)
    .lineTo(T3_bot[0], T3_bot[1])
    .threePointArc((-d - R2, 0), T3_top)
    .close()
    .extrude(H)
)

# 2. Central through bore
base = base.faces(">Z").workplane().circle(D_center / 2.0).cutThruAll()

# 3. Bolt through holes in both ears
base = (
    base.faces(">Z")
    .workplane()
    .pushPoints([(-d, 0), (d, 0)])
    .circle(D_bolt / 2.0)
    .cutThruAll()
)

# 4. Hexagonal nut pocket on Ear 1 (-d, 0)
R_hex = AF_hex / math.sqrt(3.0)
hex_pts = [
    (R_hex * math.cos(math.radians(a)), R_hex * math.sin(math.radians(a)))
    for a in [0, 60, 120, 180, 240, 300]
]

hex_wp = (
    base.faces(">Z")
    .workplane()
    .transformed(offset=(-d, 0, 0))
    .moveTo(hex_pts[0][0], hex_pts[0][1])
)
for p in hex_pts[1:]:
    hex_wp = hex_wp.lineTo(p[0], p[1])
base = hex_wp.close().cutBlind(-H_hex)

# 5. Circular screw head counterbore on Ear 2 (+d, 0)
base = (
    base.faces(">Z")
    .workplane()
    .transformed(offset=(d, 0, 0))
    .circle(D_cb / 2.0)
    .cutBlind(-H_cb)
)

# Rotate part into target camera frame
result = base.rotate((0, 0, 0), (0, 0, 1), theta)
