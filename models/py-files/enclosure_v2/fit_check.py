# Internal hardware fit-check mockups placed inside each bay to verify exact clearances.
import math
import bpy
from breadboard_840.body_mesh import create_body_object
from breadboard_840.details_mesh import create_backing_layers, create_dovetail_tabs, cut_dovetail_slots
from breadboard_840.materials import build_materials
from breadboard_840.silkscreen import create_silkscreen
from breadboard_840.wire_utils import add_box, add_cylinder, add_text_label
from . import spec

def _add_real_breadboard(col, cx, cy, z_base):
    # Insert the real 830-hole 3D breadboard with silkscreen into the left enclosure bay.
    bb_mats = build_materials()
    bb_root = bpy.data.objects.new("Fit_Breadboard_830_Root", None)
    bb_root.location = (cx, cy, z_base)
    bb_root.rotation_euler = (0.0, 0.0, math.pi * 0.5)
    col.objects.link(bb_root)
    body = create_body_object(col, bb_mats)
    cut_dovetail_slots(body, col)
    tabs = create_dovetail_tabs(col, bb_mats)
    foam, liner = create_backing_layers(col, bb_mats)
    silk = create_silkscreen(col, bb_mats)
    for child in (body, tabs, foam, liner, *silk):
        child.parent = bb_root

def populate_hardware_fit_check(col, mats):
    # Place real 830-hole breadboard and dimensionally accurate hardware inside each walled bay.
    z0 = spec.FLOOR + 0.0004

    # 1. Real 830-pin (63-row) breadboard (55.0 x 171.5 x 9.5 mm) in Left Bay (64.3 x 190.0 mm).
    bb_x = spec.BB_CENTER_X
    _add_real_breadboard(col, bb_x, 0.0, z0)
    z_bb = z0 + 0.0095

    # Detailed ESP32-WROOM-32 DevKit (28.0 x 51.5 mm) seated on real 2.54 mm male pin headers (top 20.2 mm).
    ex = bb_x + 0.001
    add_box("Fit_ESP32_PCB", (ex, 0.0, z_bb + 0.00334), (0.0280, 0.0515, 0.0016), mats["probe_body"], col)
    add_box("Fit_ESP32_RFCan", (ex, 0.0110, z_bb + 0.00574), (0.0155, 0.0180, 0.0032), mats["steel"], col)
    add_box("Fit_ESP32_Ant", (ex, 0.0226, z_bb + 0.00474), (0.0160, 0.0052, 0.0012), mats["ic_black"], col)
    add_box("Fit_ESP32_CP2102", (ex, -0.0090, z_bb + 0.00474), (0.0055, 0.0055, 0.0012), mats["ic_black"], col)
    add_box("Fit_ESP32_USB", (ex, -0.0242, z_bb + 0.00554), (0.0078, 0.0056, 0.0028), mats["metal"], col)
    for side, dx in (("L", -0.0115), ("R", 0.0115)):
        add_box(f"Fit_ESP32_Hdr_{side}", (ex + dx, -0.001, z_bb + 0.00127), (0.0024, 0.0390, 0.00254), mats["ic_black"], col)
        add_box(f"Fit_ESP32_Pins_{side}", (ex + dx, -0.001, z_bb + 0.00454), (0.0014, 0.0380, 0.0008), mats["gold"], col)
    for tag, dx in (("EN", -0.0068), ("BOOT", 0.0068)):
        add_box(f"Fit_ESP32_Btn_{tag}", (ex + dx, -0.0210, z_bb + 0.00494), (0.0032, 0.0042, 0.0016), mats["metal"], col)

    add_box("Fit_DS18B20_Adp", (bb_x + 0.006, 0.0381, z_bb + 0.0038), (0.0060, 0.0120, 0.0076), mats["term_green"], col)

    # 2. 3-Slot Parallel 18650 Battery Holder (76.0 x 60.0 x 21.0 mm) with 2 red cells in Top-Right Bay.
    bx, by = 0.033, 0.056
    add_box("Fit_BatHolder", (bx, by, z0 + 0.0085), (0.0760, 0.0600, 0.0170), mats["probe_body"], col)
    for idx, dy in enumerate((-0.018, 0.0)):
        add_cylinder(f"Fit_CellRed_{idx + 1}", (bx, by + dy, z0 + 0.0115), 0.0082, 0.064, mats["cell_red"], col, (0.0, math.pi * 0.5, 0.0))
    add_text_label("FitLbl_Bat", "2x RED 18650\n76 x 60 mm BAY", (bx, by + 0.018, z0 + 0.022), 0.0034, mats["silk_white"], col)

    # 3. Waveshare Solar Power Manager (D) (65.2 x 56.2 x 16.0 mm) in Mid-Right Bay.
    px, py = 0.036, -0.0072
    add_box("Fit_PowerMgr", (px, py, z0 + 0.0050), (0.0652, 0.0562, 0.0020), mats["pcb_blue"], col)
    add_box("Fit_PM_Inductor", (px + 0.006, py + 0.011, z0 + 0.0090), (0.010, 0.010, 0.006), mats["ic_black"], col)
    add_box("Fit_PM_5VOut", (px - 0.028, py, z0 + 0.0105), (0.008, 0.012, 0.009), mats["term_green"], col)
    add_box("Fit_PM_BatSock", (px, py + 0.025, z0 + 0.0085), (0.012, 0.006, 0.005), mats["conn_white"], col)
    add_box("Fit_PM_USBC", (px + 0.029, spec.USBC_Y, z0 + 0.0080), (0.008, 0.009, 0.004), mats["metal"], col)
    add_box("Fit_PM_Solar", (px + 0.028, spec.SOLAR_Y, z0 + 0.0105), (0.008, 0.012, 0.009), mats["term_green"], col)
    add_cylinder("Fit_PM_SolPos", (px + 0.028, spec.SOLAR_Y + 0.0028, z0 + 0.0152), 0.0014, 0.0006, mats["brass"], col)
    add_cylinder("Fit_PM_SolGnd", (px + 0.028, spec.SOLAR_Y - 0.0028, z0 + 0.0152), 0.0014, 0.0006, mats["brass"], col)
    add_text_label("FitLbl_PM", "POWER MANAGER (D)\n65.2 x 56.2 mm", (px - 0.004, py - 0.012, z0 + 0.008), 0.0030, mats["silk_white"], col)

    # 4. Bottom-Right Bay: TTL485 (16x42), SEN0161 pH (32x43), and SPI microSD module (24x34) at right wall.
    tx, ty = 0.004, -0.064
    add_box("Fit_TTL485", (tx, ty, z0 + 0.0050), (0.0160, 0.0420, 0.0020), mats["pcb_red"], col)
    add_box("Fit_TTL_Term", (tx, ty - 0.017, z0 + 0.0095), (0.0110, 0.0080, 0.0080), mats["term_green"], col)
    add_box("Fit_TTL_IC", (tx, ty + 0.002, z0 + 0.0072), (0.0055, 0.0065, 0.0024), mats["ic_black"], col)
    add_text_label("FitLbl_TTL", "TTL485", (tx, ty + 0.013, z0 + 0.008), 0.0023, mats["silk_white"], col)

    phx, phy = 0.031, -0.070
    add_box("Fit_PH_PCB", (phx, phy, z0 + 0.0050), (0.0320, 0.0430, 0.0020), mats["probe_body"], col)
    add_box("Fit_PH_Pot", (phx - 0.008, phy + 0.008, z0 + 0.0095), (0.0090, 0.0050, 0.0080), mats["btn_blue"], col)
    add_cylinder("Fit_PH_PotScrew", (phx - 0.008, phy + 0.008, z0 + 0.0140), 0.0013, 0.0010, mats["brass"], col)
    add_box("Fit_PH_IC", (phx + 0.006, phy - 0.002, z0 + 0.0072), (0.0060, 0.0080, 0.0024), mats["ic_black"], col)
    add_cylinder("Fit_PH_BNC", (phx, -0.095, z0 + 0.0120), 0.0058, 0.016, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("FitLbl_PH", "pH BOARD\n32 x 43 mm", (phx, phy - 0.013, z0 + 0.008), 0.0026, mats["silk_white"], col)

    sdx, sdy = 0.061, spec.SD_SLOT_Y
    add_box("Fit_SD_PCB", (sdx, sdy, z0 + 0.0050), (0.0240, 0.0340, 0.0020), mats["pcb_blue"], col)
    add_box("Fit_SD_Cage", (sdx + 0.0045, sdy, z0 + 0.0076), (0.0145, 0.0145, 0.0030), mats["metal"], col)
    add_box("Fit_SD_Card", (sdx + 0.0145, sdy, z0 + 0.0074), (0.0070, 0.0110, 0.0012), mats["probe_body"], col)
    add_text_label("FitLbl_SD", "microSD\nSPI 5V", (sdx - 0.002, sdy + 0.011, z0 + 0.009), 0.0024, mats["silk_white"], col)

def add_lid_mounted_ui(col, mats, lid):
    # Mount horizontal 0.96" OLED inside underside lid cradle + two 12x12 buttons with 4 legs through lid.
    objs = []
    px, py = spec.OLED_PCB_XY
    ox, oy = spec.OLED_WIN_XY
    z_under = spec.BASE_H_LOW
    objs.append(add_box("LidUI_OLED_PCB", (px, py, z_under - 0.0024), (0.0273, 0.0278, 0.0016), mats["pcb_blue"], col))
    objs.append(add_box("LidUI_OLED_Glass", (ox, oy, z_under - 0.0008), (0.0242, 0.0148, 0.0016), mats["oled_glass"], col))
    objs.append(add_text_label("LidUI_OLED_Txt", "SOILSENSE\n0.96 OLED", (ox, oy, z_under + 0.0002), 0.0022, mats["oled_cyan"], col))
    objs.append(add_box("LidUI_OLED_Hdr", (px, py + 0.0124, z_under - 0.0044), (0.0102, 0.0024, 0.0024), mats["dupont"], col))
    for idx, ckey in enumerate(("black", "red", "blue", "green")):
        pin_x = px + (idx - 1.5) * 0.00254
        objs.append(add_box(f"LidUI_OLED_Pin_{idx}", (pin_x, py + 0.0156, z_under - 0.0044), (0.0006, 0.0056, 0.0006), mats["metal"], col))
        objs.append(add_box(f"LidUI_OLED_Plug_{idx}", (pin_x, py + 0.0205, z_under - 0.0044), (0.0020, 0.0064, 0.0020), mats[ckey], col))

    z_pfloor = spec.TOTAL_H_LOW - spec.BTN_POCKET_DEPTH
    for bname, (bx, by), cmat in (("Scan", spec.SCAN_BTN_XY, mats["btn_blue"]), ("View", spec.VIEW_BTN_XY, mats["white"])):
        objs.append(add_box(f"LidUI_{bname}_Body", (bx, by, z_pfloor + 0.0020), (0.0118, 0.0118, 0.0040), mats["probe_body"], col))
        objs.append(add_cylinder(f"LidUI_{bname}_Cap", (bx, by, z_pfloor + 0.0052), 0.0048, 0.0028, cmat, col))
        for idx, (dx, dy) in enumerate((
            (-spec.BTN_PIN_DX, spec.BTN_PIN_DY), (spec.BTN_PIN_DX, spec.BTN_PIN_DY),
            (-spec.BTN_PIN_DX, -spec.BTN_PIN_DY), (spec.BTN_PIN_DX, -spec.BTN_PIN_DY),
        )):
            objs.append(add_box(f"LidUI_{bname}_Pin_{idx}", (bx + dx, by + dy, z_pfloor - 0.0022), (0.0008, 0.0008, 0.0046), mats["metal"], col))
    for o in objs:
        o.parent = lid
