import cadquery as cq

u = 89.4 / 4.0

# Main bar of 4 cubes along X
bar = cq.Workplane("XY").box(4 * u, u, u).translate((0, u / 2.0, u / 2.0))

# Protruding cube attached at X in [0, u], extending to -Y
tab = cq.Workplane("XY").box(u, u, u).translate((u / 2.0, -u / 2.0, u / 2.0))

result = bar.union(tab)
