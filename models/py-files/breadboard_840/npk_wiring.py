# Complete 3D wiring assembly connecting the 840-pin breadboard, TTL485, and NPK probe.
import bpy
from . import spec
from .wire_utils import (
    add_box,
    add_breadboard_pin_plug,
    add_text_label,
    add_wire,
    build_wire_materials,
    hole_xy,
)
from .jumper_mesh import add_solid_jumper
from .npk_modules import build_npk_probe, build_ttl485_module
from .power_wiring import add_power_and_extra_wires
from .temp_wiring import add_temp_sensor_wiring
from .button_wiring import add_button_wiring
from .battery_wiring import add_battery_wiring
from .moisture_wiring import add_moisture_wiring
from .ph_oled_wiring import add_ph_and_oled_wiring
from .esp32_module import add_esp32_devkit
from .sd_solar_wiring import add_sd_and_solar_wiring

def _add_splice_coupler(name, loc, mat_a, mat_b, col, mats):
    # Represent a neat breadboard-to-probe wire junction with dual color bands.
    add_box(name + "_Body", loc, (0.0030, 0.0075, 0.0028), mats["dupont"], col)
    add_box(name + "_BandA", (loc[0], loc[1] + 0.0022, loc[2]), (0.0032, 0.0018, 0.0030), mat_a, col)
    add_box(name + "_BandB", (loc[0], loc[1] - 0.0022, loc[2]), (0.0032, 0.0018, 0.0030), mat_b, col)

def _build_legend(label_col, mats):
    # Place a compact wiring legend in the bottom-left footer below the pH board.
    lx, ly = -0.106, -0.095
    lines = (
        "WIRING MAP (LEFT)",
        "Red: J1->A3, H1->D39 | F1..F4->TTL",
        "I6->NPK brown, I4->NPK black (gray)",
        "NPK yel->A+, blue->B- | J30/31->Btns UR",
        "J43/44->Btns LR | OLED: J51..J54",
        "pH: F39=+ F38=- J62=A | R: H61-62, G61-60",
    )
    add_box("Wiring_Legend_Bg", (-0.070, -0.107, 0.0010), (0.078, 0.030, 0.0015), mats["label_bg"], label_col)
    for idx, line in enumerate(lines):
        size = 0.0022 if idx == 0 else 0.00175
        add_text_label(f"Legend_L{idx}", line, (lx, ly - idx * 0.0044, 0.0020), size, mats["silk_white"], label_col, "LEFT")

def build_npk_wiring(scene):
    # Create the Wiring_NPK_TTL collection with all requested jumpers, modules, and labels.
    wire_col = bpy.data.collections.new("Wiring_NPK_TTL")
    label_col = bpy.data.collections.new("Wiring_Labels")
    scene.collection.children.link(wire_col)
    wire_col.children.link(label_col)

    mats = build_wire_materials()
    ttl = build_ttl485_module(wire_col, mats)
    npk = build_npk_probe(wire_col, mats)
    z_top = spec.BODY_TOP

    # 1. Flat solid-core red jumper wire: J1 to A3.
    x_j1, y_j1 = hole_xy("J", 1)
    x_a3, y_a3 = hole_xy("A", 3)
    add_solid_jumper("Jumper_Red_J1_to_A3", ("J", 1), ("A", 3), [
        (x_j1, y_j1 + 0.0014),
        (x_a3, y_j1 + 0.0014),
    ], 0.0034, mats["red"], wire_col, mats)

    # 2. Flat solid-core red jumper wire: H1 to D39 along the center trough.
    _, y_h1 = hole_xy("H", 1)
    _, y_d39 = hole_xy("D", 39)
    add_solid_jumper("Jumper_Red_H1_to_D39", ("H", 1), ("D", 39), [
        (0.0016, y_h1),
        (0.0016, y_d39),
    ], 0.0024, mats["red"], wire_col, mats)

    # 3-6. Female-to-male DuPont wires: F1..F4 to TTL485 VCC, TXD, RXD, GND.
    f_routes = (
        ("Wire_F1_Black_TTL_VCC", "F", 1, "VCC", "black", 0.0165),
        ("Wire_F2_Blue_TTL_TXD", "F", 2, "TXD", "blue", 0.0155),
        ("Wire_F3_White_TTL_RXD", "F", 3, "RXD", "white", 0.0145),
        ("Wire_F4_Yellow_TTL_GND", "F", 4, "GND", "yellow", 0.0135),
    )
    for wname, col_ltr, row_n, ttl_pin, color_key, z_lift in f_routes:
        p_bb = add_breadboard_pin_plug("Plug_" + col_ltr + str(row_n), col_ltr, row_n, wire_col, mats, mats[color_key])
        p_ttl = ttl[ttl_pin]
        add_wire(wname, [
            p_bb,
            (p_bb[0] - 0.004, p_bb[1], z_top + z_lift),
            (-0.025, p_bb[1], z_top + z_lift),
            (p_ttl[0] + 0.006, p_ttl[1], p_ttl[2] + 0.004),
            p_ttl,
        ], mats[color_key], wire_col)

    # 7. Brown wire: I6 to NPK brown wire (V+).
    p_i6 = add_breadboard_pin_plug("Plug_I6", "I", 6, wire_col, mats, mats["brown"])
    j_brn = (-0.058, 0.046, 0.009)
    _add_splice_coupler("Splice_NPK_Brown", j_brn, mats["brown"], mats["brown"], wire_col, mats)
    add_wire("Wire_Brown_I6_to_NPK", [
        p_i6,
        (p_i6[0] - 0.006, p_i6[1] - 0.002, z_top + 0.011),
        (-0.040, 0.062, z_top + 0.007),
        (j_brn[0], j_brn[1] + 0.004, j_brn[2]),
    ], mats["brown"], wire_col)
    add_wire("NPK_Lead_Brown", [
        (j_brn[0], j_brn[1] - 0.004, j_brn[2]),
        (-0.064, 0.032, 0.008),
        npk["brown"],
    ], mats["brown"], wire_col)

    # 8. Gray wire: I4 to NPK black wire (GND), arching slightly above F4 yellow so I4 plug stays visible.
    p_i4 = add_breadboard_pin_plug("Plug_I4", "I", 4, wire_col, mats, mats["gray"])
    j_gnd = (-0.067, 0.046, 0.009)
    _add_splice_coupler("Splice_NPK_GND", j_gnd, mats["gray"], mats["black"], wire_col, mats)
    add_wire("Wire_Gray_I4_to_NPK_Black", [
        p_i4,
        (p_i4[0] - 0.004, p_i4[1] - 0.004, z_top + 0.016),
        (-0.044, 0.064, z_top + 0.011),
        (j_gnd[0], j_gnd[1] + 0.004, j_gnd[2]),
    ], mats["gray"], wire_col)
    add_wire("NPK_Lead_Black_GND", [
        (j_gnd[0], j_gnd[1] - 0.004, j_gnd[2]),
        (-0.072, 0.032, 0.008),
        npk["black"],
    ], mats["black"], wire_col)

    # 9-10. NPK RS485 screw terminal wires: yellow -> TTL A+, blue -> TTL B-.
    add_wire("NPK_Yellow_to_TTL_A", [
        npk["yellow"],
        (-0.090, 0.036, 0.008),
        (-0.104, 0.056, 0.009),
        (-0.104, ttl["A+"][1], ttl["A+"][2]),
        ttl["A+"],
    ], mats["yellow"], wire_col)
    add_wire("NPK_Blue_to_TTL_B", [
        npk["blue"],
        (-0.086, 0.034, 0.008),
        (-0.098, 0.054, 0.009),
        (-0.098, ttl["B-"][1], ttl["B-"][2]),
        ttl["B-"],
    ], mats["blue"], wire_col)

    pm = add_power_and_extra_wires(wire_col, label_col, mats)
    add_temp_sensor_wiring(wire_col, mats)
    add_button_wiring(wire_col, mats)
    add_battery_wiring(wire_col, mats)
    add_moisture_wiring(wire_col, mats)
    add_ph_and_oled_wiring(wire_col, mats)
    add_sd_and_solar_wiring(wire_col, mats, pm)
    add_esp32_devkit(wire_col, mats)
    return wire_col
