import cadquery as cq
import math

# Overall parameters
y_ear = 34.5
r_ear = 12.1
r_center = 26.0
thickness = 10.0

center_hole_dia = 35.0
bolt_hole_dia = 8.5
counterbore_dia = 15.0
counterbore_depth = 5.0
hex_dia = 15.5  # circumscribed diameter (flat-to-flat ~13.4 mm)

# Bitangent calculations between center waist and ears
delta_r = r_center - r_ear
sin_t = delta_r / y_ear
cos_t = math.sqrt(1.0 - sin_t**2)

# Tangent points
p0_tr = (r_center * cos_t, r_center * sin_t)
p1_tr = (r_ear * cos_t, y_ear + r_ear * sin_t)

p1_br = (r_ear * cos_t, -y_ear - r_ear * sin_t)
p0_br = (r_center * cos_t, -r_center * sin_t)

p0_bl = (-r_center * cos_t, -r_center * sin_t)
p1_bl = (-r_ear * cos_t, -y_ear - r_ear * sin_t)

p1_tl = (-r_ear * cos_t, y_ear + r_ear * sin_t)
p0_tl = (-r_center * cos_t, r_center * sin_t)

# Create main outer flange body
result = (
    cq.Workplane("XY")
    .moveTo(*p1_tr)
    .lineTo(*p0_tr)
    .threePointArc((r_center, 0), p0_br)
    .lineTo(*p1_br)
    .threePointArc((0, -y_ear - r_ear), p1_bl)
    .lineTo(*p0_bl)
    .threePointArc((-r_center, 0), p0_tl)
    .lineTo(*p1_tl)
    .threePointArc((0, y_ear + r_ear), p1_tr)
    .close()
    .extrude(thickness)
)

# Central through-hole
result = result.faces(">Z").workplane().circle(center_hole_dia / 2.0).cutThruAll()

# Bolt through-holes
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(0, y_ear), (0, -y_ear)])
    .circle(bolt_hole_dia / 2.0)
    .cutThruAll()
)

# Hexagonal nut pocket on +Y ear
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(0, y_ear)])
    .polygon(6, hex_dia, circumscribed=True)
    .cutBlind(-counterbore_depth)
)

# Circular counterbore on -Y ear
result = (
    result.faces(">Z")
    .workplane()
    .pushPoints([(0, -y_ear)])
    .circle(counterbore_dia / 2.0)
    .cutBlind(-counterbore_depth)
)
