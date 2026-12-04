import cadquery as cq

# A 12-sided regular polygonal ring (dodecagon) with a smooth circular through-hole
outer_diameter = 150.0  # circumscribed diameter of dodecagon
inner_diameter = 100.0  # diameter of central hole
height = 50.0

result = (
    cq.Workplane("XY")
    .polygon(12, outer_diameter)
    .extrude(height)
    .faces(">Z")
    .workplane()
    .circle(inner_diameter / 2.0)
    .cutThruAll()
)
