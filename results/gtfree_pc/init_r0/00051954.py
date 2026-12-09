import cadquery as cq

# Reconstruct the stepped cylinder (two concentric cylinders)
# Base cylinder: diameter 72, height 18
# Top cylinder: diameter 36, height 36
result = (
    cq.Workplane("XY")
    .circle(36)
    .extrude(18)
    .faces(">Z")
    .circle(18)
    .extrude(36)
)
