# Power Manager (5V OUT) and additional breadboard jumper wiring routes.
from . import spec
from .npk_modules import build_power_manager
from .jumper_mesh import add_solid_jumper
from .wire_utils import add_box, add_breadboard_pin_plug, add_text_label, add_wire, hole_xy

def _build_power_legend(label_col, mats):
    # Place a compact legend in the bottom-right footer matching the left Wiring Map.
    lx, ly = 0.040, -0.095
    lines = (
        "POWER, TEMP, MOIST & JUMPERS",
        "PM 5V: F6->5V J4->GND | Bat: 3x18650",
        "Temp: E2-E4 | Moist: F21 H51 A44 B61",
        "Red: J6->J39 A40->A59 C39->B49",
        "Blk: H38->H44 B38->B44 D59->I52",
        "Blu/Grn: D26->D54 C55->D29 B54->G53 D55->I54",
    )
    add_box("Power_Legend_Bg", (0.080, -0.107, 0.0010), (0.086, 0.030, 0.0015), mats["label_bg"], label_col)
    for idx, line in enumerate(lines):
        size = 0.0022 if idx == 0 else 0.00175
        add_text_label(f"PM_Legend_L{idx}", line, (lx, ly - idx * 0.0044, 0.0020), size, mats["silk_white"], label_col, "LEFT")

def add_power_and_extra_wires(wire_col, label_col, mats):
    # Build Power Manager module and route G2->F34, G3->H33, J6->J39, F6->5V, and J4->GND.
    pm = build_power_manager(wire_col, mats)
    z_top = spec.BODY_TOP

    # Flat solid-core blue jumper: G2 to F34.
    _, y_g2 = hole_xy("G", 2)
    _, y_f34 = hole_xy("F", 34)
    add_solid_jumper("Jumper_Blue_G2_to_F34", ("G", 2), ("F", 34), [
        (-0.0020, y_g2),
        (-0.0020, y_f34),
    ], 0.0014, mats["blue"], wire_col, mats)

    # Flat solid-core blue jumper: G3 to H33.
    _, y_g3 = hole_xy("G", 3)
    _, y_h33 = hole_xy("H", 33)
    add_solid_jumper("Jumper_Blue_G3_to_H33", ("G", 3), ("H", 33), [
        (-0.0068, y_g3),
        (-0.0068, y_h33),
    ], 0.0014, mats["blue"], wire_col, mats)

    # Flat solid-core red jumper: J6 to J39 (5V on row 39 left, routed cleanly between J and I columns).
    _, y_j6 = hole_xy("J", 6)
    _, y_j39 = hole_xy("J", 39)
    add_solid_jumper("Jumper_Red_J6_to_J39", ("J", 6), ("J", 39), [
        (-0.0127, y_j6),
        (-0.0127, y_j39),
    ], 0.0014, mats["red"], wire_col, mats)

    # Red male-to-male wire: F6 to Power Manager 5V OUT (5V).
    p_f6 = add_breadboard_pin_plug("Plug_F6", "F", 6, wire_col, mats, mats["red"])
    p_5v = pm["5V"]
    add_wire("Wire_Red_F6_to_PM_5V", [
        p_f6,
        (p_f6[0] + 0.006, p_f6[1], z_top + 0.0150),
        (0.022, p_f6[1], z_top + 0.0140),
        (p_5v[0] - 0.006, p_5v[1], p_5v[2] + 0.004),
        p_5v,
    ], mats["red"], wire_col)

    # Black male-to-male wire: J4 to Power Manager 5V OUT (GND), routed cleanly between rows 4 and 6.
    p_j4 = add_breadboard_pin_plug("Plug_J4", "J", 4, wire_col, mats, mats["black"])
    p_gnd = pm["GND"]
    add_wire("Wire_Black_J4_to_PM_GND", [
        p_j4,
        (p_j4[0] + 0.004, p_j4[1] - 0.0022, z_top + 0.0190),
        (0.002, p_j4[1] - 0.0022, z_top + 0.0195),
        (0.024, p_gnd[1], z_top + 0.0160),
        (p_gnd[0] - 0.006, p_gnd[1], p_gnd[2] + 0.004),
        p_gnd,
    ], mats["black"], wire_col)

    # Flat solid-core white jumper: G4 (common GND) to H18.
    _, y_g4 = hole_xy("G", 4)
    _, y_h18 = hole_xy("H", 18)
    add_solid_jumper("Jumper_White_G4_to_H18", ("G", 4), ("H", 18), [
        (-0.0098, y_g4),
        (-0.0098, y_h18),
    ], 0.0014, mats["white"], wire_col, mats)
    return pm
