# Ruler-accurate dimensions (meters) for the sleek, clamp-free SoilSense enclosure v2.
# Footprint: 180.0 x 198.0 x 83.5 mm (78 mm inner height clears 51 mm breadboard + 24 mm lid plugs).
OUTER_W = 0.1800
OUTER_L = 0.1980
WALL = 0.0030
FLOOR = 0.0030
BASE_H = 0.0810
LID_H = 0.0025
TOTAL_H = BASE_H + LID_H
INNER_H = BASE_H - FLOOR

INNER_W = OUTER_W - 2.0 * WALL
INNER_L = OUTER_L - 2.0 * WALL
DIV = 0.0024
DIV_X = -0.0218
DIV_Y_TOP = 0.0248
DIV_Y_BOT = -0.0290
DIV_V_MIN_Y = -0.0480

# Four corner bosses with shop-safe M5.5x1.5 helical screw tracks (0.35 mm radial clearance).
BOSS_R = 0.0052
LID_HOLE_R = 0.0030
LID_CSINK_R = 0.0046
THREAD_PITCH = 0.0015
SCREW_R_MIN = 0.00190
SCREW_R_MAJ = 0.00260
HOLE_R_MIN = 0.00225
HOLE_R_MAJ = 0.00295
BOSS_XY = ((-0.0824, 0.0916), (0.0824, 0.0916), (-0.0824, -0.0916), (0.0824, -0.0916))

# Lid alignment lip tolerance (0.35 mm per side for paid FDM shop printing).
LIP_TOL = 0.00035
LIP_THICK = 0.0020
LIP_DEPTH = 0.0024

# Bottom probe wall (-Y) closed round ports sized to measured cable wraps + IEC BNC spec.
PROBE_SLOTS = (
    ("PH_BNC", 0.0300, 0.0160, 0.0160, 0.0080, True),
    ("NPK_Cable", 0.0630, 0.0084, 0.0180, 0.0042, True),
    ("Moist_Cable", -0.0380, 0.0074, 0.0160, 0.0037, True),
    ("Temp_Cable", -0.0620, 0.0062, 0.0160, 0.0031, True),
)

# Right power wall (+X) cutouts: USB-C and 4 cooling vents (microSD is direct-pinned on breadboard).
USBC_Y = 0.0040
SOLAR_Y = -0.0140
VENT_YS = (0.044, 0.054, 0.064, 0.074)

# Front-strip horizontal landscape UI (OLED + flip-up top-hinged visor + horizontal Scan/View).
BB_CENTER_X = -0.0550
OLED_PCB_XY = (-0.0660, 0.0420)
OLED_WIN_XY = (-0.0680, 0.0420)
OLED_WIN_WH = (0.0175, 0.0255)
OLED_HINGE_X = -0.0530
OLED_HINGE_Z = TOTAL_H + 0.0037
SCAN_BTN_XY = (-0.0660, -0.0180)
VIEW_BTN_XY = (-0.0660, -0.0540)
PWR_SW_XY = (-0.0650, 0.0805)
PWR_SW_W = 0.0092
PWR_SW_H = 0.0142
BTN_POCKET_W = 0.0126
BTN_POCKET_H = 0.0136
BTN_POCKET_DEPTH = 0.0015
BTN_PIN_DX = 0.0028
BTN_PIN_DY = 0.0061

# Right-deck 20W solar panel (248 x 122 x 3 mm) elevated 12.0 mm on 4 slide-in C-channel edge rails.
SOLAR_LID_XY = (0.0237, 0.0000)
SOLAR_LID_WH = (0.1220, 0.2480)
SOLAR_THICK = 0.0030
SOLAR_ELEV = 0.0120
SOLAR_RAIL_Y = (0.0540, -0.0540)
SOLAR_RAIL_LEN = 0.0380
SOLAR_RAIL_PEG_DY = 0.0100
SOLAR_SLOT_XY = (0.0560, -0.0140)
