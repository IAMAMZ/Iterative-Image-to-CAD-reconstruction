import math
import cadquery as cq

# Hexagonal prism dimensions
# S is side length; distance across corners = 2*S = 74.0, distance across flats = sqrt(3)*S = 64.09
S = 37.0
H = 37.0
hole_dia = 26.0
chamfer_size = 1.5

h_flat = math.sqrt(3) / 2 * S

# Hexagon oriented with flats at -Y and +Y, corners at -X and +X
pts = [
    (-S / 2, -h_flat),
    (S / 2, -h_flat),
    (S, 0),
    (S / 2, h_flat),
    (-S / 2, h_flat),
    (-S, 0),
]

result = (
    cq.Workplane("XY")
    .polyline(pts)
    .close()
    .extrude(H)
    .faces(">Z")
    .hole(hole_dia)
    .faces(">Z")
    .edges("%CIRCLE")
    .chamfer(chamfer_size)
)
