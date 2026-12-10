import cadquery as cq
import math

# Overall dimensions
L_cc = 136.0          # Center-to-center distance between ear holes
R_mid = 42.0          # Central boss outer radius
R_ear = 22.0          # Ear outer radius
H = 16.0              # Total flange thickness

# Hole dimensions
R_hole_center = 27.0  # Central through-hole radius
R_hole_bolt = 5.5     # Bolt through-hole radius (M10 clearance)

# Recess dimensions
depth_recess = 7.5    # Depth of counterbore and hex pocket
R_counterbore = 9.5   # Circular counterbore radius
R_hex_flat = 8.5      # Distance from center to flat of hex nut pocket
R_hex_corner = R_hex_flat / math.cos(math.radians(30))  # Distance to corner

D = L_cc / 2.0

# Calculate exact external tangent points between center circle and ear circle
theta = math.asin((R_mid - R_ear) / D)
x1 = R_mid * math.sin(theta)
y1 = R_mid * math.cos(theta)
x2 = D + R_ear * math.sin(theta)
y2 = R_ear * math.cos(theta)

# Build base flange solid aligned with X-axis
base = cq.Workplane("XY").circle(R_mid).extrude(H)
ear_pos = cq.Workplane("XY").transformed(offset=(D, 0, 0)).circle(R_ear).extrude(H)
ear_neg = cq.Workplane("XY").transformed(offset=(-D, 0, 0)).circle(R_ear).extrude(H)

trap_pos_pts = [(x1, y1), (x2, y2), (x2, -y2), (x1, -y1)]
trap_pos = cq.Workplane("XY").polyline(trap_pos_pts).close().extrude(H)

trap_neg_pts = [(-x1, y1), (-x2, y2), (-x2, -y2), (-x1, -y1)]
trap_neg = cq.Workplane("XY").polyline(trap_neg_pts).close().extrude(H)

flange = base.union(ear_pos).union(ear_neg).union(trap_pos).union(trap_neg)

# Cut central hole
flange = flange.faces(">Z").workplane().circle(R_hole_center).cutThruAll()

# Cut bolt through-holes
flange = (
    flange.faces(">Z").workplane()
    .pushPoints([(D, 0), (-D, 0)])
    .circle(R_hole_bolt)
    .cutThruAll()
)

# Hex nut pocket on +D ear (flat perpendicular to long axis)
hex_pts = [
    (D + R_hex_corner * math.cos(math.radians(30 + 60 * i)),
     R_hex_corner * math.sin(math.radians(30 + 60 * i)))
    for i in range(6)
]
flange = flange.faces(">Z").workplane().polyline(hex_pts).close().cutBlind(-depth_recess)

# Circular counterbore on -D ear
flange = (
    flange.faces(">Z").workplane()
    .pushPoints([(-D, 0)])
    .circle(R_counterbore)
    .cutBlind(-depth_recess)
)

# Rotate into target orientation (long axis along 120° direction)
result = flange.rotate((0, 0, 0), (0, 0, 1), 120.0)
