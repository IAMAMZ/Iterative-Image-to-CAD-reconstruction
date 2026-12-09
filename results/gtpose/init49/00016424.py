import cadquery as cq

# Overall dimensions
length = 264.5  # Along Y
width = 38.0    # Along X (thickness)
height = 88.0   # Along Z

# Base block centered in X and Y, sitting on Z=0
# Y ranges from -length/2 to +length/2: [-132.25, 132.25]
# X ranges from -width/2 to +width/2: [-19.0, 19.0]
# Z ranges from 0 to height: [0, 88.0]

result = cq.Workplane("XY").box(width, length, height, centered=(True, True, False))

# Feature 1: Big tab at -Y end
# The tab is flush with -X face and bottom (Z=0).
# It steps down from the top and is cut away from the +X face.
tab_len = 28.0
tab_height = 58.0
tab_cut_x = 16.0  # Cut depth from +X face

# Cut the top portion at -Y end across the full width
# From Y = -length/2 to -length/2 + tab_len
cut_top = (
    cq.Workplane("XY", origin=(0, -length/2 + tab_len/2, tab_height))
    .box(width + 2.0, tab_len, height - tab_height + 2.0, centered=(True, True, False))
)
result = result.cut(cut_top)

# Cut the +X side portion of the tab
cut_side = (
    cq.Workplane("XY", origin=(width/2 - tab_cut_x/2, -length/2 + tab_len/2, 0))
    .box(tab_cut_x + 1.0, tab_len + 1.0, tab_height + 1.0, centered=(True, True, False))
)
result = result.cut(cut_side)

# Feature 2: Small step/notch at +Y end
# Small step down at the top of the +Y end across the full width
notch_len = 14.0
notch_depth = 10.0

cut_notch = (
    cq.Workplane("XY", origin=(0, length/2 - notch_len/2, height - notch_depth))
    .box(width + 2.0, notch_len + 1.0, notch_depth + 2.0, centered=(True, True, False))
)
result = result.cut(cut_notch)
