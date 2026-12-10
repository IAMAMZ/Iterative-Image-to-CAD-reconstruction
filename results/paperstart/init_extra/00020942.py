import cadquery as cq
import math

# Bounding box target: 98.9 x 31.0 x 34.6 (X x Y x Z)
L_ear = 39.45      # Distance from center to ear hole along X
R_center = 15.5    # Center outer radius (total width = 31.0)
R_ear = 10.0       # Ear outer radius (total length = 2 * (39.45 + 10.0) = 98.9)
H_max = 34.6       # Peak height at center
H_ear = 12.0       # Ear height / flange thickness

# 1. Base 2D outline in XY plane
alpha = math.asin((R_center - R_ear) / L_ear)
cos_a = math.cos(alpha)
sin_a = math.sin(alpha)

xc1, yc1 = R_center * sin_a, R_center * cos_a
xc2, yc2 = -R_center * sin_a, R_center * cos_a

xe1, ye1 = L_ear + R_ear * sin_a, R_ear * cos_a
xe2, ye2 = -L_ear - R_ear * sin_a, R_ear * cos_a

flange_wire = (
    cq.Workplane("XY")
    .moveTo(xe1, ye1)
    .lineTo(xc1, yc1)
    .threePointArc((0, R_center), (xc2, yc2))
    .lineTo(xe2, ye2)
    .threePointArc((-L_ear - R_ear, 0), (xe2, -ye2))
    .lineTo(xc2, -yc2)
    .threePointArc((0, -R_center), (xc1, -yc1))
    .lineTo(xe1, -ye1)
    .threePointArc((L_ear + R_ear, 0), (xe1, ye1))
    .close()
)

flange_solid = flange_wire.extrude(H_max + 5.0)

# 2. Arched elevation profile in XZ plane
xz_pts = [(55.0, 0.0), (55.0, H_ear), (28.0, H_ear)]

# Smooth ramp from right ear up to center plateau
n_pts = 10
for i in range(1, n_pts):
    t = i / float(n_pts)
    x = 28.0 - t * 16.0
    z = H_ear + (H_max - H_ear) * (1.0 - math.cos(math.pi * t)) / 2.0
    xz_pts.append((x, z))

xz_pts.append((-12.0, H_max))

# Smooth ramp down from center plateau to left ear
for i in range(1, n_pts):
    t = i / float(n_pts)
    x = -12.0 - t * 16.0
    z = H_max - (H_max - H_ear) * (1.0 - math.cos(math.pi * t)) / 2.0
    xz_pts.append((x, z))

xz_pts.extend([(-28.0, H_ear), (-55.0, H_ear), (-55.0, 0.0)])

profile_solid = (
    cq.Workplane("XZ")
    .polyline(xz_pts)
    .close()
    .extrude(50.0, both=True)
)

result = flange_solid.intersect(profile_solid)

# 3. Holes
# Center through-hole
result = result.cut(
    cq.Workplane("XY").circle(11.0).extrude(H_max + 10.0)
)

# Ear bolt holes
result = result.cut(
    cq.Workplane("XY", origin=(L_ear, 0, 0)).circle(4.5).extrude(H_max + 10.0)
)
result = result.cut(
    cq.Workplane("XY", origin=(-L_ear, 0, 0)).circle(4.5).extrude(H_max + 10.0)
)

# Hex nut pockets on top of ears
hex_cut_r = (
    cq.Workplane("XY", origin=(L_ear, 0, H_ear))
    .polygon(6, 15.0)
    .extrude(-6.0)
)
hex_cut_l = (
    cq.Workplane("XY", origin=(-L_ear, 0, H_ear))
    .polygon(6, 15.0)
    .extrude(-6.0)
)
result = result.cut(hex_cut_r).cut(hex_cut_l)
