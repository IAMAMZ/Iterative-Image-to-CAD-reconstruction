import cadquery as cq

# Base block dimensions
base_width = 50.0   # along X
base_length = 100.0 # along Y
base_height = 15.0  # along Z

# Upper boss block dimensions
boss_width = 34.0   # along X
boss_length = 50.0  # along Y
boss_height = 12.0  # along Z

# Build the stepped block
result = (
    cq.Workplane("XY")
    .box(base_width, base_length, base_height)
    .faces(">Z")
    .workplane()
    .rect(boss_width, boss_length)
    .extrude(boss_height)
)
