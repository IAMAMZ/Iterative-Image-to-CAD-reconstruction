import cadquery as cq
import math

# Dimensions based on visual proportions and silhouette bounds
R = 2.0
L = 10.0
y0 = 1.8
z_dist = y0 * math.sqrt(3)
chamf = 0.25

def make_cylinder(y, z):
    return (
        cq.Workplane("YZ", origin=(-L / 2, y, z))
        .circle(R)
        .extrude(L)
        .edges()
        .chamfer(chamf)
    )

# Three cylinders forming an inverted equilateral triangle
c_bottom = make_cylinder(0.0, -z_dist / 2)
c_top_left = make_cylinder(-y0, z_dist / 2)
c_top_right = make_cylinder(y0, z_dist / 2)

result = c_bottom.union(c_top_left).union(c_top_right)
