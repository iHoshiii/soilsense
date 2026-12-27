# Ruler-accurate internal hardware fit-check mockups placed inside each enclosure bay.
import math
import bpy
from breadboard_840.body_mesh import create_body_object
from breadboard_840.details_mesh import create_backing_layers, create_dovetail_tabs, cut_dovetail_slots
from breadboard_840.materials import build_materials
from breadboard_840.silkscreen import create_silkscreen
from breadboard_840.wire_utils import add_box, add_cylinder, add_text_label
from . import spec

def _add_real_breadboard(col, cx, cy, z_base):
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
    # Place every ruler-measured module inside its +1.5 mm/side bay to verify clearances.
    z0 = spec.FLOOR + 0.0004
    bb_x = spec.BB_CENTER_X
    _add_real_breadboard(col, bb_x, 0.0, z0)
    z_bb = z0 + 0.0098

    # ESP32-WROOM-32 DevKit + DS18B20 adapter (24 x 21 x 12 mm measured) on breadboard.
    ex = bb_x + 0.001
    add_box("Fit_ESP32_PCB", (ex, 0.0, z_bb + 0.0034), (0.0280, 0.0515, 0.0016), mats["probe_body"], col)
    add_box("Fit_ESP32_RFCan", (ex, 0.0110, z_bb + 0.0058), (0.0155, 0.0180, 0.0032), mats["steel"], col)
    add_box("Fit_ESP32_Ant", (ex, 0.0226, z_bb + 0.0048), (0.0160, 0.0052, 0.0012), mats["ic_black"], col)
    add_box("Fit_ESP32_CP2102", (ex, -0.0090, z_bb + 0.0048), (0.0055, 0.0055, 0.0012), mats["ic_black"], col)
    add_box("Fit_ESP32_USB", (ex, -0.0242, z_bb + 0.0056), (0.0078, 0.0056, 0.0028), mats["metal"], col)
    for side, dx in (("L", -0.0115), ("R", 0.0115)):
        add_box(f"Fit_ESP32_Hdr_{side}", (ex + dx, -0.001, z_bb + 0.0013), (0.0024, 0.0390, 0.0026), mats["ic_black"], col)
        add_box(f"Fit_ESP32_Pins_{side}", (ex + dx, -0.001, z_bb + 0.0046), (0.0014, 0.0380, 0.0008), mats["gold"], col)
    # Straight-pin DS18B20 adapter standing vertically on E16-E18 (21 mm wide x 24 mm tall + green terminal).
    tx_ds, ty_ds = bb_x + 0.00381, 0.0381
    add_box("Fit_DS18B20_Hdr", (tx_ds, ty_ds, z_bb + 0.0013), (0.0024, 0.0076, 0.0026), mats["dupont"], col)
    add_box("Fit_DS18B20_PCB", (tx_ds + 0.0004, ty_ds, z_bb + 0.0148), (0.0016, 0.0210, 0.0240), mats["pcb_blue"], col)
    add_box("Fit_DS18B20_Adp", (tx_ds + 0.0054, ty_ds, z_bb + 0.0210), (0.0086, 0.0155, 0.0105), mats["term_green"], col)

    # 2. 3-Slot 18650 Battery Holder (80 x 60 x 22 mm measured) with 2 red 64x18 mm cells in Top-Right Bay.
    bx, by = 0.033, 0.060
    add_box("Fit_BatHolder", (bx, by, z0 + 0.0110), (0.0800, 0.0600, 0.0220), mats["probe_body"], col)
    for idx, dy in enumerate((-0.018, 0.0)):
        add_cylinder(f"Fit_CellRed_{idx + 1}", (bx, by + dy, z0 + 0.0130), 0.0090, 0.064, mats["cell_red"], col, (0.0, math.pi * 0.5, 0.0))
    add_text_label("FitLbl_Bat", "2x RED 18650\n80 x 60 x 22 mm", (bx, by + 0.018, z0 + 0.023), 0.0034, mats["silk_white"], col)

    # 3. Waveshare Solar Power Manager (D) (45.0 x 40.0 x 10.1 mm cited datasheet) in Mid-Right Bay.
    px, py = 0.038, -0.002
    add_box("Fit_PowerMgr", (px, py, z0 + 0.0040), (0.0450, 0.0400, 0.0020), mats["pcb_blue"], col)
    add_box("Fit_PM_Inductor", (px + 0.004, py + 0.008, z0 + 0.0075), (0.009, 0.009, 0.005), mats["ic_black"], col)
    add_box("Fit_PM_5VOut", (px - 0.018, py, z0 + 0.0085), (0.008, 0.012, 0.008), mats["term_green"], col)
    add_box("Fit_PM_BatSock", (px, py + 0.017, z0 + 0.0075), (0.012, 0.006, 0.005), mats["conn_white"], col)
    add_box("Fit_PM_USBC", (px + 0.019, spec.USBC_Y, z0 + 0.0070), (0.008, 0.009, 0.004), mats["metal"], col)
    add_box("Fit_PM_Solar", (px + 0.018, spec.SOLAR_Y, z0 + 0.0085), (0.008, 0.012, 0.008), mats["term_green"], col)
    add_text_label("FitLbl_PM", "POWER MGR (D)\n45 x 40 x 10.1", (px - 0.002, py - 0.008, z0 + 0.006), 0.0026, mats["silk_white"], col)

    # 4. Straight-pin Catalex 6-pin microSD standing vertically on A56-A61 (24 mm wide x 42 mm tall).
    sd_x_pin = bb_x + 0.01397
    sd_cy = -0.06731
    z_sd = z_bb + 0.0028
    add_box("Fit_SD_Hdr", (sd_x_pin, sd_cy, z_bb + 0.0013), (0.0024, 0.0156, 0.0026), mats["dupont"], col)
    add_box("Fit_SD_PCB", (sd_x_pin + 0.0004, sd_cy, z_sd + 0.0210), (0.0016, 0.0240, 0.0420), mats["pcb_blue"], col)
    add_box("Fit_SD_Cage", (sd_x_pin + 0.0026, sd_cy, z_sd + 0.0325), (0.0032, 0.0145, 0.0155), mats["metal"], col)
    add_box("Fit_SD_Card", (sd_x_pin + 0.0024, sd_cy, z_sd + 0.0432), (0.0010, 0.0110, 0.0055), mats["probe_body"], col)
    add_text_label("FitLbl_SD", "microSD\n42mm VERT", (sd_x_pin + 0.0046, sd_cy, z_sd + 0.0220), 0.0021, mats["silk_white"], col)

    # 5. Bottom-Right Bay: pH Board (32 x 42 x 13 mm, 4.5 mm clear of NPK clamp) + TTL485 (22 x 52 x 12 mm).
    phx, phy = 0.030, -0.069
    add_box("Fit_PH_PCB", (phx, phy, z0 + 0.0050), (0.0320, 0.0420, 0.0020), mats["probe_body"], col)
    add_box("Fit_PH_Pot", (phx - 0.008, phy + 0.008, z0 + 0.0095), (0.0090, 0.0050, 0.0080), mats["btn_blue"], col)
    add_cylinder("Fit_PH_PotScrew", (phx - 0.008, phy + 0.008, z0 + 0.0140), 0.0013, 0.0010, mats["brass"], col)
    add_box("Fit_PH_IC", (phx + 0.006, phy - 0.002, z0 + 0.0072), (0.0060, 0.0080, 0.0024), mats["ic_black"], col)
    add_cylinder("Fit_PH_BNC", (phx, -0.095, z0 + 0.0126), 0.0065, 0.016, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("FitLbl_PH", "pH BOARD\n32 x 42 mm", (phx, phy - 0.012, z0 + 0.008), 0.0026, mats["silk_white"], col)

    tx, ty = 0.072, -0.0585
    add_box("Fit_TTL485", (tx, ty, z0 + 0.0050), (0.0220, 0.0520, 0.0020), mats["pcb_red"], col)
    add_box("Fit_TTL_Term", (tx, ty - 0.021, z0 + 0.0095), (0.0120, 0.0080, 0.0080), mats["term_green"], col)
    add_box("Fit_TTL_IC", (tx, ty + 0.002, z0 + 0.0072), (0.0060, 0.0070, 0.0024), mats["ic_black"], col)
    add_text_label("FitLbl_TTL", "TTL485\n22x52", (tx, ty + 0.014, z0 + 0.008), 0.0024, mats["silk_white"], col)

def add_lid_mounted_ui(col, mats, lid):
    # Landscape 28x28x3 mm OLED (19x27 glass, 4 pins at +X) + horizontal 12x13 mm Scan/View buttons.
    objs = []
    px, py = spec.OLED_PCB_XY
    ox, oy = spec.OLED_WIN_XY
    z_under = spec.BASE_H
    objs.append(add_box("LidUI_OLED_PCB", (px, py, z_under - 0.0026), (0.0280, 0.0280, 0.0016), mats["pcb_blue"], col))
    objs.append(add_box("LidUI_OLED_Glass", (ox, oy, z_under - 0.0009), (0.0190, 0.0270, 0.0020), mats["oled_glass"], col))
    txt = add_text_label("LidUI_OLED_Txt", "SOILSENSE\n0.96 OLED", (ox, oy, z_under + 0.0002), 0.0023, mats["oled_cyan"], col)
    txt.rotation_euler = (0.0, 0.0, -math.pi * 0.5)
    objs.append(txt)
    # Straight 4-pin OLED header at +X edge + 14 mm female DuPont plugs pointing down (100% clear of clamp).
    objs.append(add_box("LidUI_OLED_Hdr", (px + 0.0124, py, z_under - 0.0046), (0.0024, 0.0102, 0.0024), mats["dupont"], col))
    for idx, ckey in enumerate(("black", "red", "blue", "green")):
        pin_y = py + (idx - 1.5) * 0.00254
        objs.append(add_box(f"LidUI_OLED_Pin_{idx}", (px + 0.0124, pin_y, z_under - 0.0085), (0.0006, 0.0006, 0.0064), mats["metal"], col))
        objs.append(add_box(f"LidUI_OLED_Plug_{idx}", (px + 0.0124, pin_y, z_under - 0.0150), (0.0020, 0.0020, 0.0140), mats[ckey], col))

    z_pfloor = spec.TOTAL_H - spec.BTN_POCKET_DEPTH
    for bname, (bx, by), cmat in (("Scan", spec.SCAN_BTN_XY, mats["btn_blue"]), ("View", spec.VIEW_BTN_XY, mats["white"])):
        objs.append(add_box(f"LidUI_{bname}_Body", (bx, by, z_pfloor + 0.0035), (0.0120, 0.0130, 0.0070), mats["probe_body"], col))
        objs.append(add_cylinder(f"LidUI_{bname}_Cap", (bx, by, z_pfloor + 0.0095), 0.0065, 0.0050, cmat, col))
        for idx, (dx, dy) in enumerate((
            (-spec.BTN_PIN_DX, spec.BTN_PIN_DY), (spec.BTN_PIN_DX, spec.BTN_PIN_DY),
            (-spec.BTN_PIN_DX, -spec.BTN_PIN_DY), (spec.BTN_PIN_DX, -spec.BTN_PIN_DY),
        )):
            objs.append(add_box(f"LidUI_{bname}_Pin_{idx}", (bx + dx, by + dy, z_pfloor - 0.0020), (0.0008, 0.0008, 0.0040), mats["metal"], col))
            objs.append(add_box(f"LidUI_{bname}_Boot_{idx}", (bx + dx, by + dy, z_pfloor - 0.0105), (0.0020, 0.0020, 0.0140), mats["dupont"], col))
    swx, swy = spec.PWR_SW_XY
    objs.append(add_box("LidUI_PwrSw_Bezel", (swx, swy, spec.TOTAL_H + 0.0009), (0.0150, 0.0100, 0.0018), mats["ic_black"], col))
    objs.append(add_box("LidUI_PwrSw_Rocker", (swx + 0.0012, swy, spec.TOTAL_H + 0.0024), (0.0108, 0.0068, 0.0028), mats["red"], col))
    objs.append(add_box("LidUI_PwrSw_Body", (swx, swy, spec.TOTAL_H - 0.0065), (0.0132, 0.0086, 0.0130), mats["probe_body"], col))
    for idx, dx in enumerate((-0.0025, 0.0025)):
        objs.append(add_box(f"LidUI_PwrSw_Pin_{idx}", (swx + dx, swy, spec.TOTAL_H - 0.0155), (0.0030, 0.0008, 0.0050), mats["brass"], col))
    for o in objs:
        o.parent = lid
