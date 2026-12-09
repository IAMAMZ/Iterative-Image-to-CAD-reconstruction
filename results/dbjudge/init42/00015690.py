import cadquery as cq

# Overall dimensions
L = 55.2  # Outer length
W = 55.2  # Outer width
H = 70.0  # Height
t = 4.5  # Wall thickness

# Create U-profile
pts = [
    (-L / 2, -W / 2),
    (L / 2, -W / 2),
    (L / 2, -W / 2 + t),
    (-L / 2 + t, -W / 2 + t),
    (-L / 2 + t, W / 2 - t),
    (L / 2, W / 2 - t),
    (L / 2, W / 2),
    (-L / 2, W / 2),
]

u_prof = cq.Workplane("XY").polyline(pts).close().extrude(H)

# Fillets on vertical edges
# Outer back corners
u_prof = u_prof.edges("|Z and <X").fillet(3.5)
# Front tips
u_prof = u_prof.edges("|Z and >X").fillet(1.0)
# Inner corners
u_prof = u_prof.edges(
    cq.NearestToPointSelector((-L / 2 + t, W / 2 - t, H / 2))
).fillet(2.0)
u_prof = u_prof.edges(
    cq.NearestToPointSelector((-L / 2 + t, -W / 2 + t, H / 2))
).fillet(2.0)

# Recessed panels on the 3 outer faces
recess_depth = 0.8
panel_w = 42.0
panel_h = 52.0
panel_z = 5.0 + panel_h / 2

# 1. Back wall outer face (X = -L/2)
web_cut = (
    cq.Workplane("YZ", origin=(-L / 2, 0, panel_z))
    .rect(panel_w, panel_h)
    .extrude(recess_depth)
)
u_prof = u_prof.cut(web_cut)

# 2. Leg 1 outer face (Y = W/2)
flange1_cut = (
    cq.Workplane("XZ", origin=(0, W / 2, panel_z))
    .rect(panel_w, panel_h)
    .extrude(recess_depth)
)
u_prof = u_prof.cut(flange1_cut)

# 3. Leg 2 outer face (Y = -W/2)
flange2_cut = (
    cq.Workplane("XZ", origin=(0, -W / 2 + recess_depth, panel_z))
    .rect(panel_w, panel_h)
    .extrude(recess_depth)
)
u_prof = u_prof.cut(flange2_cut)

# Snap-fit tab at the top of the back wall
tab_w = 14.0
tab_h = 5.5
tab_th = 2.5
tab = (
    cq.Workplane("XY", origin=(-L / 2 - tab_th / 2, 0, H - tab_h / 2))
    .box(tab_th, tab_w, tab_h)
    .edges("<Z and <X")
    .chamfer(1.2)
)
u_prof = u_prof.union(tab)

# Slot under the tab
slot_w = 14.0
slot_h = 2.5
slot = (
    cq.Workplane("YZ", origin=(-L / 2 - 2, 0, H - 7.5))
    .rect(slot_w, slot_h)
    .extrude(t + 4)
)
u_prof = u_prof.cut(slot)

# Rotate part by 45 degrees to match camera alignment
result = u_prof.rotate((0, 0, 0), (0, 0, 1), 45)
