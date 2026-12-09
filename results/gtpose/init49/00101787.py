import cadquery as cq

# Dimensions estimated from visual hull bounds and photo proportions
outer_diameter = 10.2
height = 4.8
hole_diameter = 2.4
chamfer_size = 0.5

# Create the cylindrical part with chamfered outer rims and a central through hole
result = (
    cq.Workplane("XY")
    .cylinder(height, outer_diameter / 2.0)
    .faces(">Z or <Z")
    .chamfer(chamfer_size)
    .faces(">Z")
    .hole(hole_diameter)
)
