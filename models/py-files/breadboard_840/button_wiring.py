# Tactile Scan (blue) and View (white) push buttons and male-to-female breadboard wiring.
from . import spec
from .wire_utils import (
    add_box,
    add_breadboard_pin_plug,
    add_cylinder,
    add_text_label,
    add_wire,
)

def _build_tactile_button(prefix, title, cx, cy, cap_mat, col, mats, ur_band, lr_band):
    # Build a 12x12 mm 4-leg tactile push button with female DuPont boots on upper-right and lower-right legs.
    z_base = 0.0036
    add_box(prefix + "_Body", (cx, cy, z_base), (0.012, 0.012, 0.0072), mats["probe_body"], col)
    add_box(prefix + "_Plate", (cx, cy, 0.0074), (0.0108, 0.0108, 0.0005), mats["metal"], col)
    add_cylinder(prefix + "_Cap", (cx, cy, 0.0094), 0.0038, 0.0036, cap_mat, col)
    add_text_label(prefix + "_Lbl", title, (cx, cy - 0.0086, 0.0080), 0.0021, mats["silk_white"], col)

    # Four corner metal legs (UL, UR, LL, LR) protruding from left and right sides.
    leg_z = 0.0030
    for lname, dx, dy in (("UL", -0.0072, 0.0040), ("UR", 0.0072, 0.0040), ("LL", -0.0072, -0.0040), ("LR", 0.0072, -0.0040)):
        add_box(f"{prefix}_Leg_{lname}", (cx + dx, cy + dy, leg_z), (0.0030, 0.0008, 0.0008), mats["metal"], col)

    # Female DuPont sockets plugged onto the upper-right (UR) and lower-right (LR) legs.
    exits = {}
    for lname, dy, bmat in (("UR", 0.0040, ur_band), ("LR", -0.0040, lr_band)):
        bx = cx + 0.0108
        by = cy + dy
        add_box(f"{prefix}_FBoot_{lname}", (bx, by, leg_z), (0.0066, 0.0021, 0.0021), mats["dupont"], col)
        add_box(f"{prefix}_FBand_{lname}", (bx + 0.0024, by, leg_z), (0.0016, 0.00225, 0.00225), bmat, col)
        exits[lname] = (bx + 0.0034, by, leg_z)
    return exits

def add_button_wiring(wire_col, mats):
    # Place blue Scan and white View buttons left of rows 30-44 and route all 4 M-to-F wires.
    z_top = spec.BODY_TOP
    scan_btn = _build_tactile_button(
        "Btn_Scan", "SCAN (Blue)", -0.048, -0.002, mats["btn_blue"], wire_col, mats, mats["violet"], mats["white"]
    )
    view_btn = _build_tactile_button(
        "Btn_View", "VIEW (White)", -0.048, -0.025, mats["silk_white"], wire_col, mats, mats["violet"], mats["white"]
    )

    # 1. Violet M-to-F: J30 to Blue button (Scan) upper-right.
    p_j30 = add_breadboard_pin_plug("Plug_J30", "J", 30, wire_col, mats, mats["violet"])
    p_scan_ur = scan_btn["UR"]
    add_wire("Wire_Violet_J30_to_Scan_UR", [
        p_j30,
        (p_j30[0] - 0.005, p_j30[1], z_top + 0.014),
        (-0.028, p_scan_ur[1] + 0.002, z_top + 0.011),
        (p_scan_ur[0] + 0.004, p_scan_ur[1], p_scan_ur[2] + 0.004),
        p_scan_ur,
    ], mats["violet"], wire_col)

    # 2. Violet M-to-F: J31 to White button (View) upper-right.
    p_j31 = add_breadboard_pin_plug("Plug_J31", "J", 31, wire_col, mats, mats["violet"])
    p_view_ur = view_btn["UR"]
    add_wire("Wire_Violet_J31_to_View_UR", [
        p_j31,
        (p_j31[0] - 0.006, p_j31[1] - 0.003, z_top + 0.013),
        (-0.027, -0.012, z_top + 0.012),
        (p_view_ur[0] + 0.006, p_view_ur[1], p_view_ur[2] + 0.004),
        p_view_ur,
    ], mats["violet"], wire_col)

    # 3. White M-to-F: J43 to White button (View) lower-right.
    p_j43 = add_breadboard_pin_plug("Plug_J43", "J", 43, wire_col, mats, mats["white"])
    p_view_lr = view_btn["LR"]
    add_wire("Wire_White_J43_to_View_LR", [
        p_j43,
        (p_j43[0] - 0.005, p_j43[1], z_top + 0.012),
        (-0.028, p_view_lr[1] + 0.001, z_top + 0.009),
        (p_view_lr[0] + 0.004, p_view_lr[1], p_view_lr[2] + 0.004),
        p_view_lr,
    ], mats["white"], wire_col)

    # 4. White M-to-F: J44 to Blue button (Scan) lower-right.
    p_j44 = add_breadboard_pin_plug("Plug_J44", "J", 44, wire_col, mats, mats["white"])
    p_scan_lr = scan_btn["LR"]
    add_wire("Wire_White_J44_to_Scan_LR", [
        p_j44,
        (p_j44[0] - 0.007, p_j44[1] + 0.002, z_top + 0.016),
        (-0.024, -0.016, z_top + 0.016),
        (p_scan_lr[0] + 0.006, p_scan_lr[1], p_scan_lr[2] + 0.005),
        p_scan_lr,
    ], mats["white"], wire_col)
