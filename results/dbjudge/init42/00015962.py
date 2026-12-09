import cadquery as cq

length = 20.0
width = 10.0
thickness = 2.0
hole_diameter = 5.0

result = (
    cq.Workplane("XY")
    .box(width, length, thickness)
    .faces(">Z")
    .workplane()
    .pushPoints([(0, -length / 4)])
    .hole(hole_diameter)
)
