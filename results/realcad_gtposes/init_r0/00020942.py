import cadquery as cq
import math

# Flange parameters
dist = 148.0          # Distance between bolt hole centers
r_center = 52.0       # Outer radius of central circular hub
r_bore = 34.0         # Radius of central through bore
r_ear = 24.0          # Outer radius of the bolt ears
d_hole = 11.0         # Diameter of bolt through holes
thickness = 46.0      # Total flange thickness

# Hex pocket (nut trap) parameters
hex_af = 19.0         # Hex pocket width across flats (M10/M12 nut)
hex_corner_dia = hex_af / math.cos(math.radians(30))
hex_depth = 10.0      # Depth of hex pocket

# Counterbore parameters for the other ear
cb_dia = 20.0
cb_depth = 8.0

# Tilt angle in the X-Z plane (degrees)
alpha = 36.0

# Calculate exact tangent geometry between center circle and ears
L = dist / 2.0
beta = math.asin((r_center - r_ear) / L)
x1 = r_center * math.sin(beta)
y1 = r_center * math.cos(beta)
x2 = L + r_ear * math.sin(beta)
y2 = r_ear * math.cos(beta)

# Build 2D profile on XY workplane
# Ear 1 is at +L (hex pocket), Ear 2 is at -L (round counterbore)
profile = (
    cq.Workplane("XY")
    .moveTo(x1, y1)
    .lineTo(x2, y2)
    .threePointArc((L + r_ear, 0.0), (x2, -y2))
    .lineTo(x1, -y1)
    .threePointArc((0.0, -r_center), (-x1, -y1))
    .lineTo(-x2, -y2)
    .threePointArc((-L - r_ear, 0.0), (-x2, y2))
    .lineTo(-x1, y1)
    .threePointArc((0.0, r_center), (x1, y1))
    .close()
)

# Extrude symmetrically about XY plane
body = profile.extrude(thickness / 2.0, both=True)

# Central bore through hole
body = body.faces(">Z").workplane().circle(r_bore).cutThruAll()

# Bolt holes
# Ear 1: through hole + hex nut pocket on +Z face
body = body.faces(">Z").workplane().moveTo(L, 0.0).circle(d_hole / 2.0).cutThruAll()
body = body.faces(">Z").workplane().moveTo(L, 0.0).polygon(6, hex_corner_dia).cutBlind(-hex_depth)

# Ear 2: through hole + round counterbore on +Z face
body = body.faces(">Z").workplane().moveTo(-L, 0.0).circle(d_hole / 2.0).cutThruAll()
body = body.faces(">Z").workplane().moveTo(-L, 0.0).circle(cb_dia / 2.0).cutBlind(-cb_depth)

# Fillet outer edges slightly
try:
    body = body.edges("|Z").fillet(1.5)
except Exception:
    pass

# Rotate model into target camera coordinate system:
# 1) Rotate -90 deg around X so front face (+Z) points towards +Y
# 2) Rotate alpha deg around Y so Ear 1 tilts to bottom-left (+X, -Z)
#    and Ear 2 tilts to top-right (-X, +Z)
result = body.rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 1, 0), alpha)
