import cadquery as cq

# Overall dimensions from bounding box: 99.0 x 38.9 x 28.2 (X x Y x Z)
# The part is an arched bridge/tunnel with a faceted exterior and a cylindrical inner arch.
# The inner arch is based on a classic 3-4-5 right triangle:
# radius = 55.0, center at (0, 0, -33.0), reaching Z = 22.0 at peak and Z = 0 at X = +-44.0.

pts = [
    (-49.5, 0.0),
    (49.5, 0.0),
    (49.5, 7.5),
    (37.5, 21.0),
    (18.0, 28.2),
    (-18.0, 28.2),
    (-37.5, 21.0),
    (-49.5, 7.5),
]

# Base solid extruded along Y
base = cq.Workplane("XZ").polyline(pts).close().extrude(38.9, both=True)

# Inner cylindrical cutout
cut_cylinder = (
    cq.Workplane("XZ", origin=(0, 0, -33.0))
    .circle(55.0)
    .extrude(50.0, both=True)
)

result = base.cut(cut_cylinder)
