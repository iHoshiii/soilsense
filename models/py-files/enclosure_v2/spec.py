# Ruler-accurate dimensions (meters) for the sleek, clamp-free SoilSense enclosure v2.
# Footprint: 170.0 x 198.0 x 42.5 mm (fits 220x220 mm print beds, >= +2.0 mm/side bay clearance).
OUTER_W = 0.1700
OUTER_L = 0.1980
WALL = 0.0030
FLOOR = 0.0030
BASE_H = 0.0400
LID_H = 0.0025
TOTAL_H = BASE_H + LID_H
INNER_H = BASE_H - FLOOR

INNER_W = OUTER_W - 2.0 * WALL
INNER_L = OUTER_L - 2.0 * WALL
DIV = 0.0024
DIV_X = -0.0168
DIV_Y_TOP = 0.0248
DIV_Y_BOT = -0.0340

# Four corner bosses with shop-safe M5.5x1.5 helical screw tracks (0.35 mm radial clearance).
BOSS_R = 0.0052
LID_HOLE_R = 0.0030
LID_CSINK_R = 0.0046
THREAD_PITCH = 0.0015
SCREW_R_MIN = 0.00190
SCREW_R_MAJ = 0.00260
HOLE_R_MIN = 0.00225
HOLE_R_MAJ = 0.00295
BOSS_XY = ((-0.0774, 0.0916), (0.0774, 0.0916), (-0.0774, -0.0916), (0.0774, -0.0916))

# Lid alignment lip tolerance (0.35 mm per side for paid FDM shop printing).
LIP_TOL = 0.00035
LIP_THICK = 0.0020
LIP_DEPTH = 0.0024

# Bottom probe wall (-Y) flush snug clamshell ports: (name, cx, width, z_center, half_h, is_round).
PROBE_SLOTS = (
    ("PH_BNC", 0.0290, 0.0132, 0.0154, 0.0066, True),
    ("NPK_Cable", -0.0020, 0.0064, 0.0180, 0.0032, True),
    ("Moist_Cable", -0.0340, 0.0066, 0.0160, 0.0020, False),
    ("Temp_Cable", -0.0600, 0.0056, 0.0160, 0.0028, True),
)

# Right power wall (+X) cutouts: USB-C, external microSD slot, and 4 cooling vents.
USBC_Y = 0.0040
SOLAR_Y = -0.0140
SD_SLOT_Y = -0.0660
VENT_YS = (0.044, 0.054, 0.064, 0.074)

# Left-deck lid UI sized to rounded-up ruler specs (OLED 28x28 PCB / 27x19 glass; buttons 13x12 body).
BB_CENTER_X = -0.0500
OLED_PCB_XY = (-0.0500, 0.0560)
OLED_WIN_XY = (-0.0500, 0.0540)
OLED_WIN_WH = (0.0255, 0.0175)
OLED_HINGE_X = -0.0660
OLED_HINGE_Z = TOTAL_H + 0.0014
SCAN_BTN_XY = (-0.0620, -0.0560)
VIEW_BTN_XY = (-0.0360, -0.0560)
BTN_POCKET_W = 0.0136
BTN_POCKET_H = 0.0126
BTN_POCKET_DEPTH = 0.0015
BTN_PIN_DX = 0.0061
BTN_PIN_DY = 0.0028

# Right-deck solar panel cradle placeholder (resize once actual solar panel is measured).
SOLAR_LID_XY = (0.0340, 0.0020)
SOLAR_LID_WH = (0.0780, 0.1540)
SOLAR_THICK = 0.0050
SOLAR_SLOT_XY = (0.0620, -0.0140)
