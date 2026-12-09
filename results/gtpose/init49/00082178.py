import cadquery as cq
import math

def octagon_pts(x0, z0, D):
    r = D / 2.0
    c = D * (1.0 - 1.0 / math.sqrt(2))
    return [
        (x0 + r - c, z0 + r),
        (x0 - r + c, z0 + r),
        (x0 - r, z0 + r - c),
        (x0 - r, z0 - r + c),
        (x0 - r + c, z0 - r),
        (x0 + r - c, z0 - r),
        (x0 + r, z0 - r + c),
        (x0 + r, z0 + r - c),
    ]

# Overall bounding box: ~ 75.2 (X) x 46.4 (Y) x 80.4 (Z)
L_Y = 46.4

# Octagon dimensions
D_top = 26.0
D_bot = 28.0

# Positions
Z_bot = 14.0
Z_top = 80.4 - D_top / 2.0  # 67.4
X_top = 75.2 / 2.0 - D_top / 2.0  # 24.6

# 1. Bottom octagonal prism
bot_pts = octagon_pts(0.0, Z_bot, D_bot)
bot = cq.Workplane("XZ").polyline(bot_pts).close().extrude(L_Y, both=True)

# 2. Top-left octagonal prism
top_l_pts = octagon_pts(-X_top, Z_top, D_top)
top_l = cq.Workplane("XZ").polyline(top_l_pts).close().extrude(L_Y, both=True)

# 3. Top-right octagonal prism
top_r_pts = octagon_pts(X_top, Z_top, D_top)
top_r = cq.Workplane("XZ").polyline(top_r_pts).close().extrude(L_Y, both=True)

# 4. Connecting bridge/arms between bottom and top lobes
bridge_pts = [
    (-14.0, 19.799),
    (-29.985, 54.4),
    (-24.6, 60.0),    # Overlap inside top-left lobe
    (-19.215, 54.4),
    (-4.0, 34.0),
    (4.0, 34.0),
    (19.215, 54.4),
    (24.6, 60.0),     # Overlap inside top-right lobe
    (29.985, 54.4),
    (14.0, 19.799),
    (0.0, 14.0),      # Overlap inside bottom lobe
]

bridge = cq.Workplane("XZ").polyline(bridge_pts).close().extrude(L_Y, both=True)

# Combine into single solid
result = bot.union(top_l).union(top_r).union(bridge)
