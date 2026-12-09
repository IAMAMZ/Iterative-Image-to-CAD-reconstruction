import cadquery as cq

# 3D printed calibration cube
size = 40.0

result = cq.Workplane("XY").box(size, size, size)
