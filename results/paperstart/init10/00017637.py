import cadquery as cq

# Dimensions of the C-clamp
H = 100.0       # Total height
L = 74.0        # Total jaw length
W = 32.0        # Width (extrusion depth)
T_top = 22.0    # Top jaw thickness
T_bottom = 14.0 # Bottom jaw thickness
T_back = 18.0   # Back column thickness
r_fillet = 2.0  # Fillet radius for longitudinal edges

# 2D profile of the C-clamp in the XZ plane
pts = [
    (0.0, 0.0),
    (L, 0.0),
    (L, T_bottom),
    (T_back, T_bottom),
    (T_back, H - T_top),
    (L, H - T_top),
    (L, H),
    (0.0, H)
]

result = (
    cq.Workplane("XZ")
    .polyline(pts)
    .close()
    .extrude(W / 2.0, both=True)
    .edges("|Y")
    .fillet(r_fillet)
    .translate((-L / 2.0, 0, -H / 2.0))
    .rotate((0, 0, 0), (0, 0, 1), 135)
)
