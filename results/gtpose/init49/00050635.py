import cadquery as cq

# Overall dimensions
W = 100.0  # Width along X
L = 172.0  # Length along Y
H = 13.0   # Height along Z

# Pry tab dimensions on diagonally opposite corners
tab_w = 5.3       # Protrusion width in X
tab_l = 25.0      # Length along Y
tab_flat_h = 2.5  # Vertical rim thickness at top of tab
chamfer_h = 5.3   # 45-degree chamfer height under tab

# Main rectangular body
main = cq.Workplane("XY").box(W, L, H, centered=(True, True, False))

# Corner coordinates for tab at (+X, -Y)
x0 = W / 2.0
y0 = -L / 2.0
eps = 0.1

z_chamfer_bot = H - tab_flat_h - chamfer_h
z_chamfer_top = H - tab_flat_h

# Underside 45-degree chamfer of the tab
tab_chamfer = (
    cq.Workplane("XY", origin=(0, 0, z_chamfer_bot))
    .polyline([(x0, y0), (x0 + eps, y0), (x0, y0 + eps * tab_l / tab_w)])
    .close()
    .workplane(offset=chamfer_h)
    .polyline([(x0, y0), (x0 + tab_w, y0), (x0, y0 + tab_l)])
    .close()
    .loft()
)

# Top vertical rim of the tab
tab_top = (
    cq.Workplane("XY", origin=(0, 0, z_chamfer_top))
    .polyline([(x0, y0), (x0 + tab_w, y0), (x0, y0 + tab_l)])
    .close()
    .extrude(tab_flat_h)
)

tab1 = tab_chamfer.union(tab_top)

# Second tab at (-X, +Y) via 180-degree rotational symmetry
tab2 = tab1.rotate((0, 0, 0), (0, 0, 1), 180)

# Final solid
result = main.union(tab1).union(tab2)
