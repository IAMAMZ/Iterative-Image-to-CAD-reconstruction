import cadquery as cq

# Main body dimensions
length_x = 83.1
width_y = 18.5
height_z = 41.0

# Tabs (mounting ears) on opposite sides
tab_len = 12.0
tab_width = 4.5
tab_height = 16.0

# Top corner notches
notch_x = 5.0
notch_y = 5.0
notch_z = 4.5

# Base block, sitting on Z=0
result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=(True, True, False))

# Tab 1 at (+X, +Y), centered in Z
tab1 = (
    cq.Workplane("XY")
    .box(tab_len, tab_width, tab_height, centered=False)
    .translate((length_x / 2 - tab_len, width_y / 2, (height_z - tab_height) / 2))
)

# Tab 2 at (-X, -Y), centered in Z
tab2 = (
    cq.Workplane("XY")
    .box(tab_len, tab_width, tab_height, centered=False)
    .translate((-length_x / 2, -width_y / 2 - tab_width, (height_z - tab_height) / 2))
)

result = result.union(tab1).union(tab2)

# Notch 1 at (+X, -Y, top)
notch1 = (
    cq.Workplane("XY")
    .box(notch_x, notch_y, notch_z, centered=False)
    .translate((length_x / 2 - notch_x, -width_y / 2, height_z - notch_z))
)

# Notch 2 at (-X, +Y, top)
notch2 = (
    cq.Workplane("XY")
    .box(notch_x, notch_y, notch_z, centered=False)
    .translate((-length_x / 2, width_y / 2 - notch_y, height_z - notch_z))
)

result = result.cut(notch1).cut(notch2)
