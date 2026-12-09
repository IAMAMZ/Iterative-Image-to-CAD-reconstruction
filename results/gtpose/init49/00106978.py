import cadquery as cq

L = 198.0       # Total length along Y
W = 66.0        # Base width along X
H = 32.0        # Total height along Z
skirt_h = 4.0   # Vertical skirt height at the base
top_w = 18.0    # Width of the top flat strip
end_run = 26.0  # Inward run of the hipped end slopes

# Solid 1: Cross-section in XZ plane, extruded along Y
s1 = (
    cq.Workplane("XZ")
    .moveTo(-W / 2, 0)
    .lineTo(W / 2, 0)
    .lineTo(W / 2, skirt_h)
    .lineTo(top_w / 2, H)
    .lineTo(-top_w / 2, H)
    .lineTo(-W / 2, skirt_h)
    .close()
    .extrude(L + 20, both=True)
)

# Solid 2: Side profile in YZ plane with hipped ends, extruded along X
s2 = (
    cq.Workplane("YZ")
    .moveTo(-L / 2, -5)
    .lineTo(L / 2, -5)
    .lineTo(L / 2, skirt_h)
    .lineTo(L / 2 - end_run, H)
    .lineTo(-(L / 2 - end_run), H)
    .lineTo(-L / 2, skirt_h)
    .close()
    .extrude(W + 20, both=True)
)

# Intersect the two profiles to form the hipped ridge body
result = s1.intersect(s2)
