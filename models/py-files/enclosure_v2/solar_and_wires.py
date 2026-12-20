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
    # Route internal harnesses through divider notches, high-deck solar down lid slot, and probes out bottom.
    z_div = spec.FLOOR + 0.017

    # 1. Solar Panel mounted on Right High Deck inside 4 detachable corner locks; leads drop into SOLAR IN.
    sx, sy = spec.SOLAR_LID_XY
    sw, sh = spec.SOLAR_LID_WH
    solar = build_solar_panel(sx, sy, spec.TOTAL_H_HIGH + 0.0002, sw - 0.0004, sh - 0.0004, col, mats, parent=lid_obj)
    pm_solar_pos = (0.064, spec.SOLAR_Y + 0.0028, spec.FLOOR + 0.012)
    pm_solar_gnd = (0.064, spec.SOLAR_Y - 0.0028, spec.FLOOR + 0.012)
    add_wire("Enc_Solar_Red_Pos", [
        pm_solar_pos, (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y + 0.0028, spec.BASE_H_HIGH - 0.005), solar["under_pos"],
    ], mats["red"], col, 0.00080)
    add_wire("Enc_Solar_Black_GND", [
        pm_solar_gnd, (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y - 0.0028, spec.BASE_H_HIGH - 0.005), solar["under_gnd"],
    ], mats["black"], col, 0.00080)

    # 2. Battery pack (2 red + 2 black) through top divider notch (_Pass_BatPM) + white 4-pin plug to Power Manager.
    add_box("Enc_Bat_4PinPlug", (0.036, spec.DIV_Y_TOP, z_div + 0.001), (0.011, 0.014, 0.005), mats["conn_white"], col)
    for idx, (dx, ckey) in enumerate(((-0.0033, "red"), (-0.0011, "red"), (0.0011, "black"), (0.0033, "black"))):
        x = 0.036 + dx
        add_wire(f"Enc_BatLead_{idx}", [(x, 0.034, 0.016), (x, spec.DIV_Y_TOP, z_div + 0.001), (x, 0.016, 0.011)], mats[ckey], col, 0.00065)

    # 3. Power Manager 5V OUT (5V red, GND black) through center divider notch (_Pass_PMBB) above ESP32 to rails.
    add_wire("Enc_PM_5V_to_BB", [(0.006, -0.004, 0.012), (-0.0085, -0.004, z_div), (-0.014, 0.030, 0.016), (-0.065, 0.030, 0.016), (-0.065, 0.052, 0.015)], mats["red"], col, 0.00080)
    add_wire("Enc_PM_GND_to_BB", [(0.006, -0.011, 0.012), (-0.0085, -0.011, z_div), (-0.016, 0.028, 0.016), (-0.062, 0.028, 0.016), (-0.062, 0.046, 0.015)], mats["black"], col, 0.00080)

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

    # 6. Realistic external probes exiting cleanly through the center of the 4 snug clamshell ports.
    z_exit_low = 0.0145
    z_exit_high = 0.0185

    # Liquid pH BNC electrode: silver BNC plug + rubber boot -> coax cable fanned right -> electrode + blue cap.
    add_cylinder("Enc_BNC_Plug", (0.031, -0.104, 0.0154), 0.0056, 0.010, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_BNC_Boot", (0.031, -0.112, 0.0154), 0.0038, 0.007, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_wire("Enc_PH_Coax", [(0.031, -0.115, 0.0154), (0.042, -0.126, 0.010), (0.056, -0.134, 0.007)], mats["probe_body"], col, 0.0018)
    add_cylinder("Enc_PH_Body", (0.056, -0.166, 0.0065), 0.0056, 0.064, mats["probe_body"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_PH_Cap", (0.056, -0.202, 0.0065), 0.0060, 0.014, mats["btn_blue"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_PH", "pH ELECTRODE", (0.056, -0.216, 0.012), 0.0026, mats["silk_white"], col)

    # 3-Pin RS485 Soil NPK Probe: cable through NPK clamp -> fanned slightly right -> epoxy head + 3 steel prongs.
    add_wire("Enc_NPK_Jacket", [(0.004, -0.092, z_exit_high), (0.004, -0.109, z_exit_high), (0.012, -0.125, 0.008)], mats["probe_body"], col, 0.0022)
    add_wire("Enc_Ext_NPK_Yel", [(0.002, -0.082, 0.014), (0.003, -0.094, z_exit_high)], mats["yellow"], col, 0.00060)
    add_wire("Enc_Ext_NPK_Blu", [(0.006, -0.082, 0.014), (0.005, -0.094, z_exit_high)], mats["blue"], col, 0.00060)
    add_cylinder("Enc_NPK_Gland", (0.012, -0.126, 0.008), 0.0038, 0.009, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_box("Enc_NPK_Head", (0.012, -0.145, 0.007), (0.036, 0.030, 0.012), mats["probe_body"], col)
    for idx, dx in enumerate((-0.011, 0.0, 0.011)):
        add_cylinder(f"Enc_NPK_Prong_{idx}", (0.012 + dx, -0.186, 0.007), 0.0015, 0.052, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_NPK", "NPK PROBE", (0.012, -0.218, 0.012), 0.0026, mats["silk_white"], col)

    # DFRobot SEN0308 Capacitive Moisture Sensor: 4 leads through clamp -> collar + blade + 2 gold pads.
    for dx, ckey in ((-0.0018, "yellow"), (-0.0006, "black"), (0.0006, "black"), (0.0018, "red")):
        add_wire("Enc_Ext_Moist_" + ckey + f"{dx:.4f}", [(-0.026 + dx, -0.072, 0.016), (-0.026 + dx, -0.092, z_exit_low), (-0.026 + dx, -0.109, z_exit_low), (-0.030 + dx, -0.125, 0.006)], mats[ckey], col, 0.00055)
    add_box("Enc_Moist_Collar", (-0.030, -0.132, 0.0065), (0.022, 0.016, 0.008), mats["ic_black"], col)
    add_box("Enc_Moist_Blade", (-0.030, -0.170, 0.0030), (0.020, 0.068, 0.0024), mats["probe_body"], col)
    for dx in (-0.0042, 0.0042):
        add_box(f"Enc_Moist_Gold_{dx:.4f}", (-0.030 + dx, -0.174, 0.0044), (0.0042, 0.048, 0.0004), mats["gold"], col)
    add_text_label("Enc_ExtLbl_Moist", "MOISTURE", (-0.030, -0.210, 0.008), 0.0026, mats["silk_white"], col)

    # DS18B20 Waterproof Temp Probe: routed along left wall clear of OLED -> jacket through low slot -> steel tube.
    for dx, ckey in ((-0.0010, "yellow"), (0.0, "red"), (0.0010, "black")):
        add_wire("Enc_Ext_Temp_" + ckey, [(-0.036 + dx, 0.034, 0.016), (-0.071 + dx, 0.034, 0.015), (-0.071 + dx, -0.086, 0.015), (-0.052 + dx, -0.092, z_exit_low)], mats[ckey], col, 0.00050)
    add_wire("Enc_Temp_Jacket", [(-0.052, -0.092, z_exit_low), (-0.052, -0.109, z_exit_low), (-0.066, -0.127, 0.005)], mats["probe_body"], col, 0.0018)
    add_cylinder("Enc_Temp_Shrink", (-0.066, -0.132, 0.005), 0.0034, 0.012, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_Temp_Steel", (-0.066, -0.160, 0.005), 0.0030, 0.046, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_Temp", "DS18B20", (-0.066, -0.192, 0.009), 0.0026, mats["silk_white"], col)
