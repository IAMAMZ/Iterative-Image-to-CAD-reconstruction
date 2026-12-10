import cadquery as cq
import math


def octagon_pts(r_flat):
    r_corner = r_flat / math.cos(math.radians(22.5))
    return [
        (
            r_corner * math.cos(math.radians(22.5 + i * 45)),
            r_corner * math.sin(math.radians(22.5 + i * 45)),
        )
        for i in range(8)
    ]


# Dimensions
H = 142.0
r_main = 15.5
r_bead = 17.0
r_groove = 14.5
rim_thick = 2.0
recess_depth = 1.5

# Main octagonal column
main = cq.Workplane("XY").polyline(octagon_pts(r_main)).close().extrude(H)

# Chamfer top and bottom outer edges
main = main.edges(">Z").chamfer(0.8)
main = main.edges("<Z").chamfer(0.8)

# Top face octagonal recess
r_inner = r_main - rim_thick
recess = (
    cq.Workplane("XY", origin=(0, 0, H - recess_depth))
    .polyline(octagon_pts(r_inner))
    .close()
    .extrude(recess_depth + 1.0)
)
main = main.cut(recess)

# Cut groove near bottom (Z = 18.5 to 21.0)
groove_cutter = (
    cq.Workplane("XY", origin=(0, 0, 18.5))
    .rect(60, 60)
    .extrude(2.5)
    .cut(
        cq.Workplane("XY", origin=(0, 0, 17.5))
        .polyline(octagon_pts(r_groove))
        .close()
        .extrude(4.5)
    )
)
main = main.cut(groove_cutter)

# Raised collar / bead (Z = 21.0 to 24.5)
bead = (
    cq.Workplane("XY", origin=(0, 0, 21.0))
    .polyline(octagon_pts(r_bead))
    .close()
    .extrude(3.5)
)
bead = bead.edges(">Z or <Z").chamfer(0.8)

result = main.union(bead)
