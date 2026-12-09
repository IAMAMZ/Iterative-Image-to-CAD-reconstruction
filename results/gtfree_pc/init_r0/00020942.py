import cadquery as cq
import math

# Overall bounding box: 98.9 x 31.0 x 34.6 (X x Y x Z)
# The part is a 2-bolt flange / mounting bracket with a central circular boss,
# sloped transitions to two ear lobes with bolt holes and hex nut pockets.

# Dimensions
total_length = 98.9
total_width = 31.0
total_height = 34.6

R1 = total_width / 2.0  # Central boss radius = 15.5
R2 = 11.0               # Ear lobe radius
d = (total_length / 2.0) - R2  # Ear center distance = 38.45 mm

# Calculate exact tangent points between center circle (0,0, R1) and ear circle (d, 0, R2)
delta_R = R1 - R2
sin_theta = delta_R / d
cos_theta = math.sqrt(1.0 - sin_theta**2)

# Tangent points on right side (upper and lower)
T1 = (R1 * sin_theta, R1 * cos_theta)
T2 = (d + R2 * sin_theta, R2 * cos_theta)
T1_lower = (T1[0], -T1[1])
T2_lower = (T2[0], -T2[1])

# Tangent points on left side (upper and lower)
T3 = (-T1[0], T1[1])
T4 = (-T2[0], T2[1])
T3_lower = (-T1[0], -T1[1])
T4_lower = (-T2[0], -T2[1])

# Construct 2D base profile
profile = (
    cq.Workplane("XY")
    .moveTo(T1[0], T1[1])
    .lineTo(T2[0], T2[1])
    .threePointArc((d + R2, 0), (T2_lower[0], T2_lower[1]))
    .lineTo(T1_lower[0], T1_lower[1])
    .threePointArc((0, -R1), (T3_lower[0], T3_lower[1]))
    .lineTo(T4_lower[0], T4_lower[1])
    .threePointArc((-d - R2, 0), (T4[0], T4[1]))
    .lineTo(T3[0], T3[1])
    .threePointArc((0, R1), (T1[0], T1[1]))
    .close()
)

# Extrude full blank solid
base = profile.extrude(total_height)

# Cut the top surface to step down from the central boss to the ears
ear_height = 12.5
x_flat = 13.5
x_ramp_end = 27.5

cutter_pts = [
    (-60.0, ear_height),
    (-x_ramp_end, ear_height),
    (-x_flat, total_height),
    (-x_flat, total_height + 5.0),
    (x_flat, total_height + 5.0),
    (x_flat, total_height),
    (x_ramp_end, ear_height),
    (60.0, ear_height),
    (60.0, total_height + 10.0),
    (-60.0, total_height + 10.0),
]

cutter = (
    cq.Workplane("XZ")
    .polyline(cutter_pts)
    .close()
    .extrude(total_width * 2.0, both=True)
)

body = base.cut(cutter)

# Central through-hole (diameter 22 mm)
central_hole = cq.Workplane("XY").circle(11.0).extrude(total_height + 10.0)
body = body.cut(central_hole)

# Bolt holes in the ears (diameter 7.0 mm)
bolt_hole1 = cq.Workplane("XY", origin=(d, 0, 0)).circle(3.5).extrude(ear_height + 10.0)
bolt_hole2 = cq.Workplane("XY", origin=(-d, 0, 0)).circle(3.5).extrude(ear_height + 10.0)
body = body.cut(bolt_hole1).cut(bolt_hole2)

# Hex nut pockets in the ears (across-flats = 10.6 mm, depth = 5.5 mm)
hex_flat = 10.6
hex_diam = hex_flat / math.cos(math.radians(30))
hex_pocket1 = (
    cq.Workplane("XY", origin=(d, 0, ear_height))
    .polygon(6, hex_diam)
    .extrude(-5.5)
)
hex_pocket2 = (
    cq.Workplane("XY", origin=(-d, 0, ear_height))
    .polygon(6, hex_diam)
    .extrude(-5.5)
)
body = body.cut(hex_pocket1).cut(hex_pocket2)

result = body
