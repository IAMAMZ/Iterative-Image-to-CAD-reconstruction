import cadquery as cq

# Main block dimensions
length = 82.0
width = 22.0
height = 40.0

# Base block sitting on XY plane (Z=0 to 40)
result = cq.Workplane("XY").box(length, width, height, centered=(True, True, False))

# 1. Stepped-down tab at +X end:
# Top step down (from Z = 32 to 40, length 14mm)
cut_top_pos = (
    cq.Workplane("XY")
    .box(16.0, width + 4.0, 10.0, centered=(False, True, False))
    .translate((length / 2.0 - 14.0, 0, 32.0))
)
result = result.cut(cut_top_pos)

# Side step inward on the +Y side at the +X end (width reduction by 5mm)
cut_side_pos = (
    cq.Workplane("XY")
    .box(16.0, 6.0, height + 2.0, centered=(False, False, False))
    .translate((length / 2.0 - 14.0, width / 2.0 - 5.0, -1.0))
)
result = result.cut(cut_side_pos)

# 2. Stepped feature at -X end:
# Small step down at top (from Z = 35 to 40, length 7mm)
cut_top_neg = (
    cq.Workplane("XY")
    .box(9.0, width + 4.0, 10.0, centered=(False, True, False))
    .translate((-length / 2.0 - 1.0, 0, 35.0))
)
result = result.cut(cut_top_neg)

# Vertical notch/groove on +Y face near -X end
cut_groove = (
    cq.Workplane("XY")
    .box(3.0, 3.0, height + 2.0, centered=(True, False, False))
    .translate((-length / 2.0 + 8.0, width / 2.0 - 2.0, -1.0))
)
result = result.cut(cut_groove)

# Rotate part to match calibrated camera frame orientation (~28 degrees)
result = result.rotate((0, 0, 0), (0, 0, 1), 28.0)
