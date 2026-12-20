# Clean left-side subsystems: TTL485 + NPK, pH 11k/10k divider, Scan/View buttons, and OLED.
from breadboard_840 import spec
from breadboard_840.npk_modules import build_npk_probe, build_ttl485_module
from breadboard_840.ph_oled_wiring import _add_axial_resistor, _build_oled_direct, _build_ph_sensor
from breadboard_840.button_wiring import _build_tactile_button
from breadboard_840.wire_utils import add_box, add_cylinder, add_wire, hole_xy
from .rail_utils import add_flat_jumper_xy, add_rail_plug, add_term_plug, claim_hole, rail_xy

def _add_ceramic_cap(name, key_a, xy_a, key_b, xy_b, col, mats):
    # Place a small yellow-orange 100 nF ceramic decoupling capacitor between two holes.
    claim_hole(key_a, name)
    claim_hole(key_b, name)
    z_top = spec.BODY_TOP
    mx = (xy_a[0] + xy_b[0]) * 0.5
    my = (xy_a[1] + xy_b[1]) * 0.5
    add_wire(name + "_LA", [(xy_a[0], xy_a[1], z_top - 0.002), (xy_a[0], xy_a[1], z_top + 0.003), (mx - 0.001, my, z_top + 0.005)], mats["metal"], col, 0.00025)
    add_wire(name + "_LB", [(xy_b[0], xy_b[1], z_top - 0.002), (xy_b[0], xy_b[1], z_top + 0.003), (mx + 0.001, my, z_top + 0.005)], mats["metal"], col, 0.00025)
    add_cylinder(name + "_Disc", (mx, my, z_top + 0.0062), 0.0019, 0.0014, mats["gold"], col)

def _wire_ttl_and_npk(wire_col, mats):
    ttl = build_ttl485_module(wire_col, mats)
    npk = build_npk_probe(wire_col, mats)
    z_top = spec.BODY_TOP

    # TTL485 VCC -> RIGHT + (3.3V) via top row 2 bridge; GND -> LEFT - (GND) row 4.
    p_vcc = add_term_plug("Clean_TTL_VCC", "J", 2, wire_col, mats, mats["red"])
    add_flat_jumper_xy("Clean_TTL_3V3_Bus", "F2", hole_xy("F", 2), "R+2", rail_xy("R", "+", 2), [], 0.0014, mats["red"], wire_col, mats)
    add_wire("Clean_W_TTL_VCC", [p_vcc, (-0.026, p_vcc[1], z_top + 0.012), (ttl["VCC"][0] + 0.006, ttl["VCC"][1], 0.011), ttl["VCC"]], mats["red"], wire_col)

    p_gnd = add_rail_plug("Clean_TTL_GND", "L", "-", 4, wire_col, mats, mats["black"])
    add_wire("Clean_W_TTL_GND", [p_gnd, (-0.032, p_gnd[1], z_top + 0.010), ttl["GND"]], mats["yellow"], wire_col)

    # Correct WIRING_GUIDE.md mapping: TTL TXD -> D26 (J33), TTL RXD -> D27 (J34).
    p_d26 = add_term_plug("Clean_TTL_TXD", "J", 33, wire_col, mats, mats["blue"])
    add_wire("Clean_W_TTL_TXD", [p_d26, (-0.028, 0.026, z_top + 0.016), (-0.034, ttl["TXD"][1], z_top + 0.013), ttl["TXD"]], mats["blue"], wire_col)

    p_d27 = add_term_plug("Clean_TTL_RXD", "J", 34, wire_col, mats, mats["white"])
    add_wire("Clean_W_TTL_RXD", [p_d27, (-0.031, 0.022, z_top + 0.015), (-0.037, ttl["RXD"][1], z_top + 0.012), ttl["RXD"]], mats["white"], wire_col)

    # NPK power straight to LEFT + (5V) row 8 and LEFT - (GND) row 8; RS485 A+/B- to TTL.
    p_npk_v = add_rail_plug("Clean_NPK_5V", "L", "+", 8, wire_col, mats, mats["brown"])
    add_wire("Clean_W_NPK_Brown", [p_npk_v, (-0.044, 0.056, 0.012), (-0.068, 0.036, 0.009), npk["brown"]], mats["brown"], wire_col)
    p_npk_g = add_rail_plug("Clean_NPK_GND", "L", "-", 8, wire_col, mats, mats["gray"])
    add_wire("Clean_W_NPK_Black", [p_npk_g, (-0.048, 0.052, 0.011), (-0.074, 0.036, 0.009), npk["black"]], mats["black"], wire_col)
    add_wire("Clean_W_NPK_Yel", [npk["yellow"], (-0.090, 0.036, 0.008), (-0.104, 0.056, 0.009), (-0.104, ttl["A+"][1], ttl["A+"][2]), ttl["A+"]], mats["yellow"], wire_col)
    add_wire("Clean_W_NPK_Blu", [npk["blue"], (-0.086, 0.034, 0.008), (-0.098, 0.054, 0.009), (-0.098, ttl["B-"][1], ttl["B-"][2]), ttl["B-"]], mats["blue"], wire_col)

def _wire_ph_divider(wire_col, mats):
    # Build SEN0161 pH board with true 11k (10k + 1k) / 10k divider + 100nF cap to ESP32 D34 (J28).
    ph = _build_ph_sensor(wire_col, mats)
    z_top = spec.BODY_TOP

    p_pos = add_rail_plug("Clean_PH_5V", "L", "+", 58, wire_col, mats, mats["red"])
    add_wire("Clean_W_PH_Pos", [p_pos, (-0.040, ph["pos"][1] + 0.002, 0.011), ph["pos"]], mats["red"], wire_col)
    p_gnd = add_rail_plug("Clean_PH_GND", "L", "-", 60, wire_col, mats, mats["black"])
    add_wire("Clean_W_PH_GND", [p_gnd, (-0.042, ph["gnd"][1], 0.010), ph["gnd"]], mats["black"], wire_col)

    # Divider on rows 14-18 left: A -> J14, 10k (H14->H15) + 1k (G15->G16) = 11k, 10k (F16->F18->L-18).
    p_sig = add_term_plug("Clean_PH_Sig", "J", 14, wire_col, mats, mats["blue"])
    add_wire("Clean_W_PH_Sig", [p_sig, (-0.040, 0.042, 0.015), (-0.046, -0.052, 0.014), ph["sig"]], mats["blue"], wire_col)

    for key, owner in (("H14", "R10k_top"), ("H15", "R10k_top"), ("G15", "R1k_top"), ("G16", "R1k_top"), ("F16", "R10k_bot"), ("F18", "R10k_bot")):
        claim_hole(key, owner)
    _add_axial_resistor("Clean_R10k_Top", ("H", 14), ("H", 15), ("brown", "black", "black", "red", "brown"), 0.0044, wire_col, mats)
    _add_axial_resistor("Clean_R1k_Top", ("G", 15), ("G", 16), ("brown", "black", "black", "brown", "brown"), 0.0056, wire_col, mats)
    _add_axial_resistor("Clean_R10k_Bot", ("F", 16), ("F", 18), ("brown", "black", "black", "red", "brown"), 0.0044, wire_col, mats)
    add_flat_jumper_xy("Clean_PH_Div_GND", "J18", hole_xy("J", 18), "L-18", rail_xy("L", "-", 18), [], 0.0014, mats["black"], wire_col, mats)
    _add_ceramic_cap("Clean_Cap_pH", "I16", hole_xy("I", 16), "L-16", rail_xy("L", "-", 16), wire_col, mats)

    # Midpoint J16 (2.38V max at 5V input) straight down to ESP32 D34 at J28.
    _, y16 = hole_xy("J", 16)
    _, y28 = hole_xy("J", 28)
    add_flat_jumper_xy("Clean_PH_to_D34", "J16", hole_xy("J", 16), "J28", hole_xy("J", 28), [(-0.0154, y16), (-0.0154, y28)], 0.0016, mats["blue"], wire_col, mats)

def _wire_buttons_and_oled(wire_col, mats):
    # Mount Scan (rows 42-44) and View (rows 47-49) buttons directly straddling the breadboard center trench.
    z_top = spec.BODY_TOP
    for bname, r_top, r_bot, cmat, esp_row, gnd_row in (
        ("Scan", 42, 44, mats["btn_blue"], 30, 44),
        ("View", 47, 49, mats["silk_white"], 31, 49),
    ):
        for r in (r_top, r_bot):
            claim_hole(f"F{r}", "Btn_" + bname)
            claim_hole(f"E{r}", "Btn_" + bname)
        _, y_t = hole_xy("F", r_top)
        _, y_b = hole_xy("F", r_bot)
        ymid = (y_t + y_b) * 0.5
        add_box(f"Clean_{bname}_Body", (0.0, ymid, z_top + 0.0020), (0.0078, 0.0066, 0.0040), mats["probe_body"], wire_col)
        add_cylinder(f"Clean_{bname}_Cap", (0.0, ymid, z_top + 0.0056), 0.0024, 0.0032, cmat, wire_col)
        _, y_esp = hole_xy("J", esp_row)
        x_lane = -0.0154 if bname == "Scan" else -0.0132
        add_flat_jumper_xy(f"Clean_{bname}_IO", f"J{r_top}", hole_xy("J", r_top), f"J{esp_row}", hole_xy("J", esp_row), [(x_lane, y_t), (x_lane, y_esp)], 0.0016, mats["violet"], wire_col, mats)
        add_flat_jumper_xy(f"Clean_{bname}_GND", f"J{r_bot}", hole_xy("J", r_bot), f"L-{gnd_row}", rail_xy("L", "-", gnd_row), [], 0.0014, mats["black"], wire_col, mats)

    # Direct-mount 0.96" OLED on J51..J54 with ultra-short rail power and I2C jumpers to D22/D21.
    for row in (51, 52, 53, 54):
        claim_hole(f"J{row}", "OLED")
    _build_oled_direct(wire_col, mats)
    add_flat_jumper_xy("Clean_OLED_GND", "I51", hole_xy("I", 51), "L-50", rail_xy("L", "-", 50), [], 0.0014, mats["black"], wire_col, mats)
    add_flat_jumper_xy("Clean_OLED_3V3", "F52", hole_xy("F", 52), "R+52", rail_xy("R", "+", 52), [], 0.0014, mats["red"], wire_col, mats)
    _, y53 = hole_xy("F", 53)
    _, y26 = hole_xy("B", 26)
    add_flat_jumper_xy("Clean_OLED_SCL", "F53", hole_xy("F", 53), "B26", hole_xy("B", 26), [(0.0020, y53), (0.0020, y26)], 0.0014, mats["blue"], wire_col, mats)
    _, y54 = hole_xy("F", 54)
    _, y29 = hole_xy("B", 29)
    add_flat_jumper_xy("Clean_OLED_SDA", "F54", hole_xy("F", 54), "B29", hole_xy("B", 29), [(0.0046, y54), (0.0046, y29)], 0.0022, mats["green"], wire_col, mats)

def build_clean_left_subsystems(wire_col, mats):
    _wire_ttl_and_npk(wire_col, mats)
    _wire_ph_divider(wire_col, mats)
    _wire_buttons_and_oled(wire_col, mats)
