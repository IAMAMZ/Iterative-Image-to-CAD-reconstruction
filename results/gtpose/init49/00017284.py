import cadquery as cq

# Dimensions based on photos and bounding box (33.8 x 22.7 x 34.3):
# Part consists of a main square-like block (cube) and a ramp (wedge) attached to its +X face.
# In Y, the cube spans the full width (~22.7), while the ramp occupies roughly half (~12.5) on the +Y side.
# In X, the cube has length ~20.0, and the ramp extends by ~13.8 (total X ~ 33.8).
# In Z, the cube height is ~21.5, and the ramp starts at ~14.0 and slopes down to 0.

cube_x = 20.0
cube_y = 22.7
cube_z = 21.5

ramp_dx = 13.8
ramp_y = 12.5
ramp_z = 14.0

# Build the main cube: centered in Y from -cube_y/2 to +cube_y/2, X from -cube_x to 0, Z from 0 to cube_z
cube = (
    cq.Workplane("XY")
    .box(cube_x, cube_y, cube_z, centered=(False, True, False))
    .translate((-cube_x, 0, 0))
)

# Build the ramp:
# Attached to the +X face of the cube (X = 0), spanning from Y = cube_y/2 - ramp_y to Y = cube_y/2.
# In XZ plane, it is a right triangle from (X=0, Z=ramp_z) down to (X=ramp_dx, Z=0).
y_start = cube_y / 2.0 - ramp_y

ramp = (
    cq.Workplane("XZ", origin=(0, y_start, 0))
    .polyline([(0, 0), (ramp_dx, 0), (0, ramp_z)])
    .close()
    .extrude(-ramp_y)  # Extrudes in local -Y (which is towards +Y in world coordinates)
)

result = cube.union(ramp)
