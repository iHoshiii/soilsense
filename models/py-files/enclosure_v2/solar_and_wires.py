# Solar panel placeholder and complete internal/external wire routing for the smooth enclosure.
import math
from breadboard_840.wire_utils import add_box, add_cylinder, add_text_label, add_wire
from . import spec

def build_solar_panel(cx, cy, z_base, w, h, col, mats, prefix="Solar", parent=None):
    thick, frame_t = spec.SOLAR_THICK, 0.0035
    z_mid, z_top = z_base + thick * 0.5, z_base + thick
    objs = [
        add_box(prefix + "_Frame", (cx, cy, z_mid), (w, h, thick), mats["metal"], col),
        add_box(prefix + "_Cells", (cx, cy, z_top - 0.0005), (w - 2 * frame_t, h - 2 * frame_t, 0.0014), mats["pcb_blue"], col),
    ]
    inner_w, inner_h = w - 2 * frame_t, h - 2 * frame_t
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
    # Route internal harnesses through divider notches, solar down lid slot, and probes out flush wall.
    z_div = spec.FLOOR + 0.019

    # 1. 20W Solar Panel (248 x 122 x 3 mm) mounted 12.0 mm above lid in 4 slide-in C-channel edge rails.
    sx, sy = spec.SOLAR_LID_XY
    sw, sh = spec.SOLAR_LID_WH
    solar = build_solar_panel(sx, sy, spec.TOTAL_H + spec.SOLAR_ELEV + 0.0002, sw, sh, col, mats, parent=lid_obj)
    jbox = add_box("Solar_BackJBox", (spec.SOLAR_SLOT_XY[0], spec.SOLAR_SLOT_XY[1], spec.TOTAL_H + spec.SOLAR_ELEV - 0.0050), (0.022, 0.026, 0.010), mats["probe_body"], col)
    if lid_obj is not None:
        jbox.parent = lid_obj
    add_wire("Enc_Solar_Red_Pos", [(0.056, spec.SOLAR_Y + 0.0028, 0.012), (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y + 0.0028, spec.BASE_H - 0.005), solar["under_pos"]], mats["red"], col, 0.00080)
    add_wire("Enc_Solar_Black_GND", [(0.056, spec.SOLAR_Y - 0.0028, 0.012), (spec.SOLAR_SLOT_XY[0], spec.SOLAR_Y - 0.0028, spec.BASE_H - 0.005), solar["under_gnd"]], mats["black"], col, 0.00080)

    # 2. Battery pack (2 red + 2 black) through top divider notch + white 4-pin plug to Power Manager.
    add_box("Enc_Bat_4PinPlug", (0.036, spec.DIV_Y_TOP, z_div + 0.001), (0.011, 0.014, 0.005), mats["conn_white"], col)
    for idx, (dx, ckey) in enumerate(((-0.0033, "red"), (-0.0011, "red"), (0.0011, "black"), (0.0033, "black"))):
        x = 0.036 + dx
        add_wire(f"Enc_BatLead_{idx}", [(x, 0.034, 0.018), (x, spec.DIV_Y_TOP, z_div + 0.001), (x, 0.014, 0.011)], mats[ckey], col, 0.00065)

    # 3. Power Manager 5V OUT+ through top-lid KCD11 ON/OFF switch (left of screen) to breadboard +5V rail.
    swx, swy = spec.PWR_SW_XY
    add_wire("Enc_PM_5V_to_SW", [(0.020, -0.001, 0.011), (spec.DIV_X, -0.001, z_div), (-0.032, 0.045, 0.045), (swx + 0.0025, swy, spec.TOTAL_H - 0.016)], mats["red"], col, 0.00080)
    add_wire("Enc_SW_5V_to_BB", [(swx - 0.0025, swy, spec.TOTAL_H - 0.016), (-0.078, 0.068, 0.045), (-0.078, 0.052, 0.015)], mats["red"], col, 0.00080)
    add_wire("Enc_PM_GND_to_BB", [(0.020, -0.008, 0.011), (spec.DIV_X, -0.008, z_div), (-0.029, 0.028, 0.018), (-0.075, 0.028, 0.018), (-0.075, 0.046, 0.015)], mats["black"], col, 0.00080)

    # 4. Internal sensor harnesses across open lower bay: pH board and TTL485 (microSD is direct-pinned on A56-A61).
    for idx, (dy, ckey, ty) in enumerate(((0.006, "red", -0.056), (0.003, "blue", -0.018), (0.0, "white", -0.022), (-0.003, "black", -0.062))):
        add_wire(f"Enc_TTL_Bus_{idx}", [(0.061, -0.042 + dy, 0.012), (0.020, -0.042 + dy * 0.5, 0.014), (-0.022, -0.052 + dy, 0.014), (-0.051, ty, 0.016)], mats[ckey], col, 0.00055)
    for idx, (dy, ckey, ty) in enumerate(((0.004, "red", -0.070), (0.0, "black", -0.073), (-0.004, "blue", 0.026))):
        add_wire(f"Enc_PH_Bus_{idx}", [(0.025, -0.062 + dy, 0.012), (-0.022, -0.056 + dy, 0.013), (-0.069, ty, 0.016)], mats[ckey], col, 0.00055)

    # 5. Realistic external probes exiting cleanly through the measured flush closed round ports.
    add_cylinder("Enc_BNC_Plug", (0.030, -0.105, 0.0160), 0.0065, 0.010, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_BNC_Boot", (0.030, -0.113, 0.0160), 0.0042, 0.007, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_wire("Enc_PH_Coax", [(0.030, -0.116, 0.0160), (0.026, -0.128, 0.010), (0.018, -0.136, 0.007)], mats["probe_body"], col, 0.0018)
    add_cylinder("Enc_PH_Body", (0.018, -0.168, 0.0065), 0.0056, 0.064, mats["probe_body"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_PH_Cap", (0.018, -0.204, 0.0065), 0.0060, 0.014, mats["btn_blue"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_PH", "pH ELECTRODE", (0.018, -0.218, 0.012), 0.0026, mats["silk_white"], col)

    add_wire("Enc_NPK_Jacket", [(0.063, -0.092, 0.0180), (0.063, -0.106, 0.0180), (0.067, -0.125, 0.008)], mats["probe_body"], col, 0.0036)
    add_wire("Enc_Ext_NPK_Yel", [(0.069, -0.082, 0.014), (0.062, -0.094, 0.0180)], mats["yellow"], col, 0.00060)
    add_wire("Enc_Ext_NPK_Blu", [(0.073, -0.082, 0.014), (0.064, -0.094, 0.0180)], mats["blue"], col, 0.00060)
    add_cylinder("Enc_NPK_Gland", (0.067, -0.127, 0.008), 0.0044, 0.009, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_box("Enc_NPK_Head", (0.067, -0.146, 0.007), (0.036, 0.030, 0.012), mats["probe_body"], col)
    for idx, dx in enumerate((-0.011, 0.0, 0.011)):
        add_cylinder(f"Enc_NPK_Prong_{idx}", (0.067 + dx, -0.187, 0.007), 0.0015, 0.052, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_NPK", "NPK PROBE", (0.067, -0.219, 0.012), 0.0026, mats["silk_white"], col)

    for dx, ckey in ((-0.0018, "yellow"), (-0.0006, "black"), (0.0006, "black"), (0.0018, "red")):
        add_wire("Enc_Ext_Moist_" + ckey + f"{dx:.4f}", [(-0.038 + dx, -0.072, 0.016), (-0.038 + dx, -0.092, 0.0160), (-0.038 + dx, -0.106, 0.0160), (-0.040 + dx, -0.125, 0.006)], mats[ckey], col, 0.00075)
    add_box("Enc_Moist_Collar", (-0.040, -0.133, 0.0065), (0.022, 0.016, 0.008), mats["ic_black"], col)
    add_box("Enc_Moist_Blade", (-0.040, -0.171, 0.0030), (0.020, 0.068, 0.0024), mats["probe_body"], col)
    for dx in (-0.0042, 0.0042):
        add_box(f"Enc_Moist_Gold_{dx:.4f}", (-0.040 + dx, -0.175, 0.0044), (0.0042, 0.048, 0.0004), mats["gold"], col)
    add_text_label("Enc_ExtLbl_Moist", "MOISTURE", (-0.040, -0.211, 0.008), 0.0026, mats["silk_white"], col)

    for dx, ckey in ((-0.0010, "yellow"), (0.0, "red"), (0.0010, "black")):
        add_wire("Enc_Ext_Temp_" + ckey, [(-0.049 + dx, 0.040, 0.018), (-0.082 + dx, 0.040, 0.016), (-0.082 + dx, -0.088, 0.016), (-0.062 + dx, -0.092, 0.0160)], mats[ckey], col, 0.00050)
    add_wire("Enc_Temp_Jacket", [(-0.062, -0.092, 0.0160), (-0.062, -0.106, 0.0160), (-0.076, -0.127, 0.005)], mats["probe_body"], col, 0.0025)
    add_cylinder("Enc_Temp_Shrink", (-0.076, -0.133, 0.005), 0.0034, 0.012, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))
    add_cylinder("Enc_Temp_Steel", (-0.076, -0.161, 0.005), 0.0030, 0.046, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Enc_ExtLbl_Temp", "DS18B20", (-0.076, -0.193, 0.009), 0.0026, mats["silk_white"], col)
