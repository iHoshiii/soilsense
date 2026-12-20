# Physical dimensions (meters) for the 3D-printable 2-piece SoilSense enclosure.
# Total footprint: 154.0 x 196.0 x 44.0 mm (fits standard 220x220 mm build plates).
OUTER_W = 0.1540
OUTER_L = 0.1960
WALL = 0.0030
FLOOR = 0.0030
BASE_H = 0.0410
LID_H = 0.0030
TOTAL_H = BASE_H + LID_H
INNER_H = BASE_H - FLOOR

INNER_W = OUTER_W - 2.0 * WALL
INNER_L = OUTER_L - 2.0 * WALL
DIV = 0.0024
DIV_X = -0.0085
DIV_Y_TOP = 0.0238
DIV_Y_BOT = -0.0382

# Four M3 corner screw bosses positioned clear of all internal PCBs and breadboard.
BOSS_R = 0.0045
BOSS_HOLE_R = 0.0015
LID_HOLE_R = 0.0017
LID_CSINK_R = 0.0032
BOSS_XY = ((-0.0702, 0.0912), (0.0702, 0.0912), (-0.0702, -0.0912), (0.0702, -0.0912))

# Lid alignment lip tolerance (0.35 mm per side for clean PLA/PETG fit).
LIP_TOL = 0.00035
LIP_THICK = 0.0020
LIP_DEPTH = 0.0025

# Bottom probe wall (-Y) top-open U-slots: (name, cx, width, depth_from_rim).
PROBE_SLOTS = (
    ("PH_BNC", 0.031, 0.0135, 0.032),
    ("NPK_Cable", 0.004, 0.0080, 0.026),
    ("Moist_Cable", -0.026, 0.0080, 0.026),
    ("Temp_Cable", -0.052, 0.0070, 0.026),
)

# Right power wall (+X) cutouts: USB-C slot, microSD slot, and 4 cooling vents (solar now enters top lid).
USBC_Y = 0.006
SOLAR_Y = -0.022
SD_SLOT_Y = -0.066
VENT_YS = (0.042, 0.052, 0.062, 0.072)

# Top lid user-interface cutouts aligned 1:1 with breadboard-mounted 0.96" OLED and tactile buttons.
BB_CENTER_X = -0.04185
OLED_WIN_XY = (-0.0539, -0.0635)
OLED_WIN_WH = (0.0170, 0.0245)
SCAN_BTN_XY = (BB_CENTER_X, -0.0267)
VIEW_BTN_XY = (BB_CENTER_X, -0.0394)
BTN_HOLE_R = 0.0046
PLUNGER_R = 0.0042

# Top-lid solar panel cradle (right half of lid, above Power Manager and battery bay).
SOLAR_LID_XY = (0.026, 0.004)
SOLAR_LID_WH = (0.084, 0.156)
SOLAR_SLOT_XY = (0.058, -0.022)
