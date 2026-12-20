# Solar panel (6V/10W) and complete internal/external wire routing for the enclosure.
import math
from breadboard_840.wire_utils import add_box, add_cylinder, add_text_label, add_wire
from . import spec

def build_solar_panel(cx, cy, z_base, w, h, col, mats, prefix="Solar", parent=None):
    # Build a dark-blue monocrystalline solar panel with aluminum frame, cell grid, and +/- leads.
    thick = 0.0050
    frame_t = 0.0035
    z_mid = z_base + thick * 0.5
    z_top = z_base + thick
    objs = []
    objs.append(add_box(prefix + "_Frame", (cx, cy, z_mid), (w, h, thick), mats["metal"], col))
    objs.append(add_box(prefix + "_Cells", (cx, cy, z_top - 0.0005), (w - 2 * frame_t, h - 2 * frame_t, 0.0014), mats["pcb_blue"], col))

    inner_w = w - 2 * frame_t
    inner_h = h - 2 * frame_t
    for i in range(1, 4):
        gx = cx - inner_w * 0.5 + inner_w * (i / 4.0)
        objs.append(add_box(f"{prefix}_GridV_{i}", (gx, cy, z_top + 0.0003), (0.0008, inner_h, 0.0003), mats["metal"], col))
    for j in range(1, 7):
        gy = cy - inner_h * 0.5 + inner_h * (j / 7.0)
        objs.append(add_box(f"{prefix}_GridH_{j}", (cx, gy, z_top + 0.0003), (inner_w, 0.0008, 0.0003), mats["metal"], col))

    objs.append(add_text_label(prefix + "_Lbl1", "SOLAR PANEL", (cx, cy + h * 0.5 + 0.0055, z_top + 0.001), 0.0030, mats["silk_white"], col))
    if parent is not None:
        for o in objs:
            o.parent = parent

    lx = cx - w * 0.5
    return {
        "pos": (lx, cy + 0.0030, z_mid),
        "gnd": (lx, cy - 0.0030, z_mid),
        "under_pos": (spec.SOLAR_SLOT_XY[0], spec.SOLAR_SLOT_XY[1] + 0.0028, z_base),
        "under_gnd": (spec.SOLAR_SLOT_XY[0], spec.SOLAR_SLOT_XY[1] - 0.0028, z_base),
    }

def add_enclosure_wires_and_probes(col, mats, lid_obj=None):
    # Route internal harnesses through divider notches, top-mounted solar down lid slot, and probes out bottom.
    z_div = spec.FLOOR + 0.022
    z_slot = spec.BASE_H - 0.008

    # 1. Solar Panel mounted directly ON TOP of the lid; red (+) and black (GND) drop down into SOLAR IN.
    sx, sy = spec.SOLAR_LID_XY
    sw, sh = spec.SOLAR_LID_WH
    solar = build_solar_panel(sx, sy, spec.TOTAL_H + 0.0003, sw - 0.0016, sh - 0.0016, col, mats, parent=lid_obj)
    pm_solar_pos = (0.064, spec.SOLAR_Y + 0.0028, spec.FLOOR + 0.012)
    pm_solar_gnd = (0.064, spec.SOLAR_Y - 0.0028, spec.FLOOR + 0.012)
    add_wire("Enc_Solar_Red_Pos", [
        pm_solar_pos, (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y + 0.0028, spec.BASE_H - 0.006), solar["under_pos"],
    ], mats["red"], col, 0.00080)
    add_wire("Enc_Solar_Black_GND", [
        pm_solar_gnd, (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y - 0.0028, spec.BASE_H - 0.006), solar["under_gnd"],
    ], mats["black"], col, 0.00080)

    # 2. Battery pack (2 red + 2 black) through top divider notch (_Pass_BatPM) + white 4-pin plug to Power Manager.
    add_box("Enc_Bat_4PinPlug", (0.036, spec.DIV_Y_TOP, z_div + 0.001), (0.011, 0.014, 0.005), mats["conn_white"], col)
    for idx, (dx, ckey) in enumerate(((-0.0033, "red"), (-0.0011, "red"), (0.0011, "black"), (0.0033, "black"))):
        x = 0.036 + dx
        add_wire(f"Enc_BatLead_{idx}", [(x, 0.034, 0.016), (x, spec.DIV_Y_TOP, z_div + 0.001), (x, 0.016, 0.011)], mats[ckey], col, 0.00065)

    # 3. Power Manager 5V OUT (5V red, GND black) through center divider notch (_Pass_PMBB) to breadboard rails.
    add_wire("Enc_PM_5V_to_BB", [(0.006, -0.004, 0.012), (-0.0085, -0.004, z_div), (-0.065, -0.004, 0.016), (-0.065, 0.050, 0.015)], mats["red"], col, 0.00080)
    add_wire("Enc_PM_GND_to_BB", [(0.006, -0.011, 0.012), (-0.0085, -0.011, z_div), (-0.062, -0.011, 0.016), (-0.062, 0.044, 0.015)], mats["black"], col, 0.00080)

    # 4. Internal sensor harnesses through bottom center divider notch (_Pass_PHBB): TTL485, pH, and microSD SPI.
    for idx, (dy, ckey, ty) in enumerate((
        (0.006, "red", -0.056), (0.003, "blue", -0.018), (0.000, "white", -0.022), (-0.003, "black", -0.062),
    )):
        add_wire(f"Enc_TTL_Bus_{idx}", [(-0.002, -0.060 + dy, 0.012), (-0.0085, -0.058 + dy, z_div), (-0.022, ty, 0.018), (-0.038, ty, 0.016)], mats[ckey], col, 0.00055)
    for idx, (dy, ckey, ty) in enumerate(((0.004, "red", -0.072), (0.0, "black", -0.075), (-0.004, "blue", 0.026))):
        add_wire(f"Enc_PH_Bus_{idx}", [(0.018, -0.070 + dy, 0.012), (-0.0085, -0.068 + dy, z_div), (-0.056, ty, 0.016)], mats[ckey], col, 0.00055)
    for idx, (dy, ckey, ty) in enumerate((
        (0.005, "orange", -0.002), (0.003, "green", -0.014), (0.001, "yellow", -0.016),
        (-0.001, "violet", -0.028), (-0.003, "black", -0.068), (-0.005, "red", -0.066),
    )):
        add_wire(f"Enc_SD_SPI_{idx}", [(0.050, spec.SD_SLOT_Y + dy, 0.014), (0.020, -0.044 + dy * 0.4, 0.019), (-0.0085, -0.062 + dy, z_div + 0.002), (-0.034, ty, 0.016)], mats[ckey], col, 0.00050)

    # 5. Internal breadboard jumper bundle + OLED/Temp/Button jumpers inside left bay.
    for idx, (x_off, y0, y1, ckey) in enumerate((
        (-0.048, 0.028, -0.018, "blue"), (-0.034, 0.036, -0.024, "blue"),
        (-0.042, -0.012, -0.050, "green"), (-0.038, -0.016, -0.052, "blue"),
        (-0.046, -0.004, -0.016, "violet"), (-0.046, -0.024, -0.020, "violet"),
    )):
        add_wire(f"Enc_BB_Jmp_{idx}", [(x_off, y0, 0.015), (x_off, (y0 + y1) * 0.5, 0.018), (x_off, y1, 0.015)], mats[ckey], col, 0.00055)

    # 6. External probes exiting cleanly through the center of all 4 bottom wall U-slots (-Y wall).
    z_exit = spec.BASE_H - 0.020
    add_cylinder("Enc_Ext_PH_Probe", (0.031, -0.122, 0.0154), 0.0046, 0.042, mats["probe_body"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_PH", "pH PROBE", (0.031, -0.148, 0.015), 0.0026, mats["silk_white"], col)

    add_wire("Enc_Ext_NPK_Yel", [(0.002, -0.082, 0.015), (0.003, -0.092, z_exit), (0.003, -0.104, z_exit), (0.003, -0.120, 0.009)], mats["yellow"], col, 0.00065)
    add_wire("Enc_Ext_NPK_Blu", [(0.006, -0.082, 0.015), (0.005, -0.092, z_exit), (0.005, -0.104, z_exit), (0.005, -0.120, 0.009)], mats["blue"], col, 0.00065)
    add_box("Enc_Ext_NPK_Head", (0.004, -0.132, 0.007), (0.024, 0.022, 0.010), mats["probe_body"], col)
    add_text_label("Enc_ExtLbl_NPK", "NPK", (0.004, -0.150, 0.013), 0.0026, mats["silk_white"], col)

    for dx, ckey in ((-0.0018, "yellow"), (-0.0006, "black"), (0.0006, "black"), (0.0018, "red")):
        add_wire("Enc_Ext_Moist_" + ckey + f"{dx:.4f}", [(-0.026 + dx, -0.072, 0.018), (-0.026 + dx, -0.092, z_exit), (-0.026 + dx, -0.104, z_exit), (-0.026 + dx, -0.120, 0.007)], mats[ckey], col, 0.00055)
    add_box("Enc_Ext_Moist_Blade", (-0.026, -0.136, 0.004), (0.018, 0.032, 0.003), mats["probe_body"], col)
    add_text_label("Enc_ExtLbl_Moist", "MOISTURE", (-0.026, -0.158, 0.008), 0.0026, mats["silk_white"], col)

    for dx, ckey in ((-0.0012, "yellow"), (0.0, "red"), (0.0012, "black")):
        add_wire("Enc_Ext_Temp_" + ckey, [(-0.036 + dx, 0.034, 0.020), (-0.052 + dx, -0.088, z_exit), (-0.052 + dx, -0.104, z_exit), (-0.052 + dx, -0.120, 0.006)], mats[ckey], col, 0.00050)
    add_cylinder("Enc_Ext_Temp_Probe", (-0.052, -0.136, 0.006), 0.0030, 0.032, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_Temp", "TEMP", (-0.052, -0.158, 0.010), 0.0026, mats["silk_white"], col)
