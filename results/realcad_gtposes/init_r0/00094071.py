import cadquery as cq

# Hexagonal prism with a central cylindrical through-hole
# Circumscribed diameter: 73.9 (across flats: 64.0)
# Height: 40.0
# Hole diameter: 25.0

result = (
    cq.Workplane("XY")
    .polygon(6, 73.9)
    .extrude(40)
    .faces(">Z")
    .hole(25)
)
