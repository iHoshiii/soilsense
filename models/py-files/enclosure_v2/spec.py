# Physical dimensions (meters) for the stepped 2-piece SoilSense enclosure.
# Footprint: 154.0 x 196.0 mm, stepped height 24.5 mm (left UI) to 38.5 mm (right solar/power).
OUTER_W = 0.1540
OUTER_L = 0.1960
WALL = 0.0030
FLOOR = 0.0030
BASE_H_LOW = 0.0220
BASE_H_HIGH = 0.0360
LID_H = 0.0025
TOTAL_H_LOW = BASE_H_LOW + LID_H
TOTAL_H_HIGH = BASE_H_HIGH + LID_H

# Smooth curved stair transition between Low Left UI deck and High Right solar/power deck.
RAMP_X0 = -0.0185
RAMP_X1 = -0.0010

INNER_W = OUTER_W - 2.0 * WALL
INNER_L = OUTER_L - 2.0 * WALL
DIV = 0.0024
DIV_X = -0.0085
DIV_Y_TOP = 0.0238
DIV_Y_BOT = -0.0382

# Four corner bosses with 3D-printable M5.5x1.5 coarse helical screw tracks (no metal screws needed).
BOSS_R = 0.0050
LID_HOLE_R = 0.0028
LID_CSINK_R = 0.0045
THREAD_PITCH = 0.0015
SCREW_R_MIN = 0.00190
SCREW_R_MAJ = 0.00260
HOLE_R_MIN = 0.00215
HOLE_R_MAJ = 0.00285
BOSS_XY = ((-0.0695, 0.0912), (0.0695, 0.0912), (-0.0695, -0.0912), (0.0695, -0.0912))

# Lid alignment lip tolerance (0.35 mm per side for clean PLA/PETG fit).
LIP_TOL = 0.00035
LIP_THICK = 0.0020
LIP_DEPTH = 0.0022

# Bottom probe wall (-Y) snug clamshell ports: (name, cx, width, z_center, half_h, is_round).
PROBE_SLOTS = (
    ("PH_BNC", 0.031, 0.0126, 0.0154, 0.0063, True),
    ("NPK_Cable", 0.004, 0.0058, 0.0185, 0.0029, True),
    ("Moist_Cable", -0.026, 0.0058, 0.0145, 0.0017, False),
    ("Temp_Cable", -0.052, 0.0050, 0.0145, 0.0025, True),
)

# Right power wall (+X) cutouts: USB-C, external microSD slot, and 4 cooling vents.
USBC_Y = 0.006
SOLAR_Y = -0.022
SD_SLOT_Y = -0.066
VENT_YS = (0.042, 0.052, 0.062, 0.072)

# Top lid left-deck UI: horizontal lid-mounted 0.96" OLED (top) + 2 lid-mounted 12x12 buttons (bottom).
BB_CENTER_X = -0.04185
OLED_PCB_XY = (-0.0450, 0.0580)
OLED_WIN_XY = (-0.0450, 0.0560)
OLED_WIN_WH = (0.0250, 0.0155)
OLED_HINGE_X = -0.0605
OLED_HINGE_Z = TOTAL_H_LOW + 0.0014
SCAN_BTN_XY = (-0.0570, -0.0560)
VIEW_BTN_XY = (-0.0330, -0.0560)
BTN_POCKET_SQ = 0.0124
BTN_POCKET_DEPTH = 0.0015
BTN_PIN_DX = 0.0061
BTN_PIN_DY = 0.0025
BTN_PIN_R = 0.00085

# Right high-deck solar panel cradle and 4 detachable corner lock positions.
SOLAR_LID_XY = (0.0375, 0.0030)
SOLAR_LID_WH = (0.0680, 0.1540)
SOLAR_THICK = 0.0050
SOLAR_SLOT_XY = (0.058, -0.022)

def profile_z(x):
    # Smooth C1 rounded-stair height profile (47 deg max ramp angle, prints without supports).
    if x <= RAMP_X0:
        return BASE_H_LOW
    if x >= RAMP_X1:
        return BASE_H_HIGH
    t = (x - RAMP_X0) / (RAMP_X1 - RAMP_X0)
    a = 0.25
    m = 1.0 / (1.0 - a)
    if t < a:
        s = 0.5 * (m / a) * t * t
    elif t <= 1.0 - a:
        s = 0.5 * m * a + m * (t - a)
    else:
        u = 1.0 - t
        s = 1.0 - 0.5 * (m / a) * u * u
    return BASE_H_LOW + (BASE_H_HIGH - BASE_H_LOW) * s
