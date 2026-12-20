# Direct breadboard-mounted 6x6x5 mm tactile buttons (SCAN blue, VIEW white) straddling center trough.
from . import spec
from .jumper_mesh import add_solid_jumper
from .wire_utils import add_box, add_cylinder, add_text_label, hole_xy

def _mount_bb_button(prefix, r_top, r_bot, cap_mat, col, mats):
    # Plug a 4-leg 6x6x5 mm tactile switch directly into F/E columns across rows r_top and r_bot.
    x_f, y_t = hole_xy("F", r_top)
    x_e, y_b = hole_xy("E", r_bot)
    cx = (x_f + x_e) * 0.5
    cy = (y_t + y_b) * 0.5
    z_bb = spec.BODY_TOP

    for tag, px, py in (("FL", x_f, y_t), ("FR", x_e, y_t), ("BL", x_f, y_b), ("BR", x_e, y_b)):
        add_box(f"{prefix}_Leg_{tag}", (px, py, z_bb + 0.0004), (0.0006, 0.0006, 0.0036), mats["metal"], col)
    add_box(prefix + "_Body", (cx, cy, z_bb + 0.00175), (0.0064, 0.0064, 0.0035), mats["probe_body"], col)
    add_box(prefix + "_Plate", (cx, cy, z_bb + 0.0036), (0.0054, 0.0054, 0.0004), mats["metal"], col)
    add_cylinder(prefix + "_Cap", (cx, cy, z_bb + 0.0044), 0.0018, 0.0016, cap_mat, col)
    add_text_label(prefix + "_Lbl", prefix.replace("Btn_", ""), (cx, cy, z_bb + 0.0054), 0.0013, mats["ic_black"], col)

def add_button_wiring(wire_col, mats):
    # Mount SCAN (blue) on F42-E44 (already shares GND on row 44) and VIEW (white) on F45-E47.
    _mount_bb_button("Btn_SCAN", 42, 44, mats["btn_blue"], wire_col, mats)
    _mount_bb_button("Btn_VIEW", 45, 47, mats["silk_white"], wire_col, mats)

    # Short flat violet jumper: G42 (SCAN top leg) to J30 (ESP32 D32).
    _, y42 = hole_xy("G", 42)
    _, y30 = hole_xy("J", 30)
    add_solid_jumper("Jumper_Violet_SCAN_G42_J30", ("G", 42), ("J", 30), [
        (-0.0144, y42),
        (-0.0144, y30),
    ], 0.0014, mats["violet"], wire_col, mats)

    # Short flat violet jumper: G45 (VIEW top leg) to J31 (ESP32 D33).
    _, y45 = hole_xy("G", 45)
    _, y31 = hole_xy("J", 31)
    add_solid_jumper("Jumper_Violet_VIEW_G45_J31", ("G", 45), ("J", 31), [
        (-0.0156, y45),
        (-0.0156, y31),
    ], 0.0022, mats["violet"], wire_col, mats)

    # Short flat black GND jumper: D47 (VIEW bottom leg) to C44 (common GND row 44 right).
    _, y47 = hole_xy("D", 47)
    _, y44 = hole_xy("C", 44)
    add_solid_jumper("Jumper_Black_VIEW_GND_D47_C44", ("D", 47), ("C", 44), [
        (0.0064, y47),
        (0.0064, y44),
    ], 0.0014, mats["black"], wire_col, mats)
