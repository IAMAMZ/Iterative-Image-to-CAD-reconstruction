import cadquery as cq

# Dimensions
H = 52.0          # Total height in Z
L_top = 32.0      # Top bar total length in Y
t = 7.0           # Thickness of top bar, stem, foot (in Z/Y) and extrusion width (in X)
w_stem = t        # Stem width in Y (centered at Y=0)
foot_overhang = 8.0  # Foot extends in -Y from the stem
fillet_r = 1.0    # Edge fillet radius

# Y coordinates
y_stem_r = w_stem / 2.0        # +3.5
y_stem_l = -w_stem / 2.0       # -3.5
y_top_r = L_top / 2.0          # +16.0
y_top_l = -L_top / 2.0         # -16.0
y_foot_l = y_stem_l - foot_overhang  # -11.5

# Z coordinates
z_base = 0.0
z_foot_top = t                 # 7.0
z_top_bot = H - t              # 45.0
z_top_top = H                  # 52.0

# 2D profile in YZ plane (local x = Y, local y = Z)
pts = [
    (y_stem_r, z_base),
    (y_stem_r, z_top_bot),
    (y_top_r, z_top_bot),
    (y_top_r, z_top_top),
    (y_top_l, z_top_top),
    (y_top_l, z_top_bot),
    (y_stem_l, z_top_bot),
    (y_stem_l, z_foot_top),
    (y_foot_l, z_foot_top),
    (y_foot_l, z_base),
]

# Extrude symmetrically along X
result = (
    cq.Workplane("YZ", origin=(-t / 2.0, 0, 0))
    .polyline(pts)
    .close()
    .extrude(t)
    .fillet(fillet_r)
)
