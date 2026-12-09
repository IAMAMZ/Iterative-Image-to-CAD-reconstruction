import cadquery as cq

# Overall dimensions
# Bounding box: ~ 60.5 x 32.8 x 22.7 (X x Y x Z)
length = 60.5
width = 32.8
height = 22.7

r_center = width / 2.0   # 16.4
r_ear = 8.25
d_ear = (length / 2.0) - r_ear  # 22.0

# Base 2D profile (stadium / 2-bolt flange shape)
base_2d = (
    cq.Workplane("XY")
    .moveTo(-d_ear, -r_ear)
    .lineTo(d_ear, -r_ear)
    .threePointArc((d_ear + r_ear, 0), (d_ear, r_ear))
    .lineTo(-d_ear, r_ear)
    .threePointArc((-d_ear - r_ear, 0), (-d_ear, -r_ear))
    .close()
)

# Ear flange height
h_ear = 9.5

# Central boss
r_hub = r_center
hub = (
    cq.Workplane("XY")
    .circle(r_hub)
    .extrude(height)
)

# Ears base
ears = base_2d.extrude(h_ear)

# Solid body uniting hub and ears
body = hub.union(ears)

# Add transition material / fillets between hub and ears
# Shoulder wedge / loft / extrude along X
shoulder = (
    cq.Workplane("XZ")
    .moveTo(-d_ear, 0)
    .lineTo(d_ear, 0)
    .lineTo(d_ear, h_ear)
    .spline([(r_hub - 2.0, height), (0, height), (-(r_hub - 2.0), height)], 
            tangents=[(-1, 0.5), (-1, 0)])
    .lineTo(-d_ear, h_ear)
    .close()
    .extrude(width / 2.0, both=True)
)

body = body.intersect(shoulder.union(
    cq.Workplane("XY").circle(r_hub).extrude(height)
).union(ears))

# Re-unite with ears and hub base to ensure clean solid
body = ears.union(hub)

# Shape the sloping top transition
cut_slope = (
    cq.Workplane("XZ")
    .moveTo(-length, height + 5)
    .lineTo(-length, h_ear)
    .lineTo(-r_hub - 2.0, h_ear)
    .threePointArc((-r_hub + 2.0, height - 3.0), (-r_hub + 5.0, height))
    .lineTo(r_hub - 5.0, height)
    .threePointArc((r_hub - 2.0, height - 3.0), (r_hub + 2.0, h_ear))
    .lineTo(length, h_ear)
    .lineTo(length, height + 5)
    .close()
    .extrude(width, both=True)
)

body = body.cut(cut_slope)

# Fillet transition between hub and ears
try:
    body = body.edges("|Z and (x > 10 or x < -10)").fillet(4.0)
except Exception:
    pass

# Central through bore
bore_d = 19.5
body = body.faces(">Z").workplane().circle(bore_d / 2.0).cutThruAll()

# Ear mounting holes (M5 / M6 clearance)
hole_d = 6.6
body = (
    body.faces("<Z")
    .workplane()
    .pushPoints([(-d_ear, 0), (d_ear, 0)])
    .circle(hole_d / 2.0)
    .cutThruAll()
)

# Hexagonal nut pockets on top of ears
# M6 nut flat-to-flat ~10mm, corner-to-corner ~11.55mm
nut_d = 11.2
nut_depth = 4.8
body = (
    body.faces("<Z")
    .workplane(offset=h_ear)
    .pushPoints([(-d_ear, 0), (d_ear, 0)])
    .polygon(6, nut_d)
    .extrude(-nut_depth, combine="cut")
)

result = body
