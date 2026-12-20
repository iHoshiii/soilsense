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
    add_box("Fit_ESP32", (bb_x + 0.001, 0.0, z_bb + 0.0095), (0.0280, 0.0515, 0.0065), mats["probe_body"], col)
    # 0.96" SSD1306 OLED (27.3 x 27.8 mm PCB, 16 x 24 mm glass) aligned directly under lid DISPLAY window.
    ox, oy = spec.OLED_WIN_XY
    add_box("Fit_OLED_PCB", (ox + 0.001, oy, z_bb + 0.0062), (0.0273, 0.0278, 0.0018), mats["pcb_blue"], col)
    add_box("Fit_OLED_Glass", (ox, oy, z_bb + 0.0080), (0.0165, 0.0242, 0.0018), mats["oled_glass"], col)
    add_text_label("Fit_OLED_Txt", "SOILSENSE\n0.96 OLED", (ox, oy, z_bb + 0.0092), 0.0022, mats["oled_cyan"], col)
    add_box("Fit_DS18B20_Adp", (bb_x + 0.006, 0.036, z_bb + 0.0080), (0.0060, 0.0120, 0.0120), mats["term_green"], col)
    # Two 6x6 mm tactile buttons plugged directly straddling the breadboard center trough (rows 43 & 48).
    for bname, (bx, by), cmat in (("Scan", spec.SCAN_BTN_XY, mats["btn_blue"]), ("View", spec.VIEW_BTN_XY, mats["white"])):
        add_box(f"Fit_{bname}_Body", (bx, by, z_bb + 0.0020), (0.0075, 0.0065, 0.0040), mats["probe_body"], col)
        add_cylinder(f"Fit_{bname}_Cap", (bx, by, z_bb + 0.0056), 0.0024, 0.0032, cmat, col)

    # 2. 3-Slot Parallel 18650 Battery Holder (76.0 x 60.0 x 21.0 mm) with 2 red cells in Top-Right Bay.
    bx, by = 0.033, 0.056
    add_box("Fit_BatHolder", (bx, by, z0 + 0.0085), (0.0760, 0.0600, 0.0170), mats["probe_body"], col)
    for idx, dy in enumerate((-0.018, 0.0)):
        add_cylinder(f"Fit_CellRed_{idx + 1}", (bx, by + dy, z0 + 0.0115), 0.0082, 0.064, mats["cell_red"], col, (0.0, math.pi * 0.5, 0.0))
    add_text_label("FitLbl_Bat", "2x RED 18650\n76 x 60 mm BAY", (bx, by + 0.018, z0 + 0.022), 0.0034, mats["silk_white"], col)

    # 3. Waveshare Solar Power Manager (D) (65.2 x 56.2 x 16.0 mm) in Mid-Right Bay.
    px, py = 0.036, -0.0072
    add_box("Fit_PowerMgr", (px, py, z0 + 0.0050), (0.0652, 0.0562, 0.0020), mats["pcb_blue"], col)
    add_box("Fit_PM_5VOut", (px - 0.028, py, z0 + 0.0105), (0.008, 0.012, 0.009), mats["term_green"], col)
    add_box("Fit_PM_BatSock", (px, py + 0.025, z0 + 0.0085), (0.012, 0.006, 0.005), mats["conn_white"], col)
    add_box("Fit_PM_USBC", (px + 0.029, spec.USBC_Y, z0 + 0.0080), (0.008, 0.009, 0.004), mats["metal"], col)
    add_box("Fit_PM_Solar", (px + 0.028, spec.SOLAR_Y, z0 + 0.0105), (0.008, 0.012, 0.009), mats["term_green"], col)
    add_cylinder("Fit_PM_SolPos", (px + 0.028, spec.SOLAR_Y + 0.0028, z0 + 0.0152), 0.0014, 0.0006, mats["brass"], col)
    add_cylinder("Fit_PM_SolGnd", (px + 0.028, spec.SOLAR_Y - 0.0028, z0 + 0.0152), 0.0014, 0.0006, mats["brass"], col)
    add_text_label("FitLbl_PM", "POWER MANAGER (D)\n65.2 x 56.2 mm", (px - 0.004, py, z0 + 0.010), 0.0032, mats["silk_white"], col)

    # 4. Bottom-Right Bay: TTL485 (16x42), SEN0161 pH (32x43), and SPI microSD module (24x32) at right wall.
    tx, ty = 0.004, -0.064
    add_box("Fit_TTL485", (tx, ty, z0 + 0.0050), (0.0160, 0.0420, 0.0020), mats["pcb_red"], col)
    add_text_label("FitLbl_TTL", "TTL485", (tx, ty, z0 + 0.009), 0.0025, mats["silk_white"], col)

    phx, phy = 0.031, -0.070
    add_box("Fit_PH_PCB", (phx, phy, z0 + 0.0050), (0.0320, 0.0430, 0.0020), mats["probe_body"], col)
    add_cylinder("Fit_PH_BNC", (phx, -0.095, z0 + 0.0120), 0.0058, 0.016, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("FitLbl_PH", "pH BOARD\n32 x 43 mm", (phx, phy + 0.002, z0 + 0.009), 0.0028, mats["silk_white"], col)

    sdx, sdy = 0.061, spec.SD_SLOT_Y
    add_box("Fit_SD_PCB", (sdx, sdy, z0 + 0.0050), (0.0240, 0.0340, 0.0020), mats["pcb_blue"], col)
    add_box("Fit_SD_Cage", (sdx + 0.0045, sdy, z0 + 0.0076), (0.0145, 0.0145, 0.0030), mats["metal"], col)
    add_box("Fit_SD_Card", (sdx + 0.0145, sdy, z0 + 0.0074), (0.0070, 0.0110, 0.0012), mats["probe_body"], col)
    add_text_label("FitLbl_SD", "microSD\nSPI 5V", (sdx - 0.002, sdy + 0.011, z0 + 0.009), 0.0024, mats["silk_white"], col)
