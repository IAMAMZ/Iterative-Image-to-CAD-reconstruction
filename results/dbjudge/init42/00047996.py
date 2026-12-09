import cadquery as cq

# Main block
main_body = (
    cq.Workplane("XY")
    .box(36, 58, 90, centered=(True, False, False))
    .edges("|Z")
    .fillet(2.0)
)

# Top ridge along -Y end
ridge = (
    cq.Workplane("XY")
    .box(36, 12, 9.5, centered=(True, False, False))
    .edges("|Z")
    .fillet(2.0)
    .edges(">Z and |X")
    .fillet(1.5)
    .translate((0, 0, 90))
)

# Base side tab extending along -X face
tab_side = (
    cq.Workplane("XY")
    .box(9, 20, 8, centered=False)
    .edges("|Z and <X")
    .fillet(3.0)
    .translate((-27, 40, 0))
)

# Base front tab extending in +Y direction
tab_front = (
    cq.Workplane("XY")
    .box(24, 16, 8, centered=False)
    .edges("|Z and >Y")
    .fillet(3.0)
    .translate((-20, 58, 0))
)

# Raised shelf on the +Y face above the front tab
shelf = (
    cq.Workplane("XY")
    .box(22, 7, 16, centered=False)
    .edges("|Z and >Y")
    .fillet(2.0)
    .translate((-18, 58, 0))
)

# Combine all components into the final solid
result = main_body.union(ridge).union(tab_side).union(tab_front).union(shelf)
