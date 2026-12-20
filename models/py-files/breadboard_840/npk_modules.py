# 3D models of the red TTL485-V2.0 MAX3485 board and 3-pin RS485 Soil NPK probe.
import math
from . import spec
from .wire_utils import add_box, add_cylinder, add_text_label

def build_ttl485_module(col, mats):
    # Build the red TTL485-V2.0 board to the left of the top breadboard rows and return pin coordinates.
    cx, cy = -0.072, 0.0762
    pcb_w, pcb_h, pcb_t = 0.042, 0.017, 0.0018
    z_base = 0.0040
    z_pcb_top = z_base + pcb_t

    add_box("TTL485_PCB", (cx, cy, z_base + pcb_t * 0.5), (pcb_w, pcb_h, pcb_t), mats["pcb_red"], col)
    add_box("TTL485_MAX3485_IC", (cx + 0.001, cy, z_pcb_top + 0.0009), (0.0065, 0.0052, 0.0018), mats["ic_black"], col)

    # 2-pin green RS485 screw terminal block on the left edge (A+ top, B- bottom).
    tx = cx - pcb_w * 0.5 + 0.0042
    add_box("TTL485_Terminal_Block", (tx, cy, z_pcb_top + 0.0048), (0.0076, 0.0112, 0.0096), mats["term_green"], col)
    a_y = cy + 0.0026
    b_y = cy - 0.0026
    add_cylinder("TTL485_Screw_A", (tx, a_y, z_pcb_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_cylinder("TTL485_Screw_B", (tx, b_y, z_pcb_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_text_label("TTL_Lbl_A", "A+", (tx + 0.0056, a_y, z_pcb_top + 0.0002), 0.0023, mats["silk_white"], col)
    add_text_label("TTL_Lbl_B", "B-", (tx + 0.0056, b_y, z_pcb_top + 0.0002), 0.0023, mats["silk_white"], col)

    # 4-pin right-angle male header on the right edge aligned vertically with rows 1 to 4.
    hx = cx + pcb_w * 0.5
    header_pins = (
        ("VCC", spec.col_x(spec.COLS - 1)),
        ("TXD", spec.col_x(spec.COLS - 2)),
        ("RXD", spec.col_x(spec.COLS - 3)),
        ("GND", spec.col_x(spec.COLS - 4)),
    )
    add_box("TTL485_Header_Base", (hx - 0.0014, cy, z_pcb_top + 0.0014), (0.0026, 0.0108, 0.0028), mats["dupont"], col)
    pins = {}
    for pin_name, py in header_pins:
        add_box("TTL_Pin_" + pin_name, (hx + 0.0026, py, z_pcb_top + 0.0014), (0.0058, 0.00065, 0.00065), mats["metal"], col)
        add_text_label("TTL_Lbl_" + pin_name, pin_name, (hx - 0.0055, py, z_pcb_top + 0.0002), 0.0018, mats["silk_white"], col)
        pins[pin_name] = (hx + 0.0055, py, z_pcb_top + 0.0014)

    # Female DuPont connector boots plugged onto the 4 male header pins (with TTL wire color bands).
    ttl_band = {"VCC": mats["black"], "TXD": mats["red"], "RXD": mats["white"], "GND": mats["yellow"]}
    female_exits = {}
    for pin_name, (px, py, pz) in pins.items():
        add_box("TTL_FBoot_" + pin_name, (px + 0.0020, py, pz), (0.0074, 0.0021, 0.0021), mats["dupont"], col)
        add_box("TTL_FBand_" + pin_name, (px + 0.0048, py, pz), (0.0018, 0.00225, 0.00225), ttl_band[pin_name], col)
        female_exits[pin_name] = (px + 0.0058, py, pz)

    add_text_label("TTL_Title", "TTL485-V2.0", (cx, cy + 0.0112, z_pcb_top + 0.001), 0.0030, mats["silk_white"], col)
    return {
        "VCC": female_exits["VCC"],
        "TXD": female_exits["TXD"],
        "RXD": female_exits["RXD"],
        "GND": female_exits["GND"],
        "A+": (tx - 0.0038, a_y, z_pcb_top + 0.0050),
        "B-": (tx - 0.0038, b_y, z_pcb_top + 0.0050),
    }

def build_npk_probe(col, mats):
    # Build the 3-pin RS485 Soil NPK probe below the TTL485 module and return 4 lead breakout points.
    cx, cy = -0.084, 0.010
    head_w, head_h, head_t = 0.044, 0.032, 0.012
    z_mid = head_t * 0.5
    add_box("NPK_Probe_Head", (cx, cy, z_mid), (head_w, head_h, head_t), mats["probe_body"], col)

    # Cable strain-relief gland exiting the top of the probe head.
    gland_y = cy + head_h * 0.5 + 0.0055
    add_cylinder("NPK_Cable_Gland", (cx, gland_y, z_mid), 0.0040, 0.011, mats["ic_black"], col, (math.pi * 0.5, 0.0, 0.0))

    # Three stainless steel soil prongs extending downward from the probe head.
    prong_len = 0.034
    prong_y = cy - head_h * 0.5 - prong_len * 0.5
    for idx, dx in enumerate((-0.014, 0.0, 0.014)):
        add_cylinder(f"NPK_Prong_{idx + 1}", (cx + dx, prong_y, z_mid), 0.0017, prong_len, mats["steel"], col, (math.pi * 0.5, 0.0, 0.0))

    add_text_label("NPK_Title_1", "RS485 SOIL", (cx, cy + 0.0045, head_t + 0.0002), 0.0030, mats["silk_white"], col)
    add_text_label("NPK_Title_2", "NPK PROBE", (cx, cy - 0.0020, head_t + 0.0002), 0.0030, mats["silk_white"], col)
    add_text_label("NPK_Title_3", "(3-Pin)", (cx, cy - 0.0082, head_t + 0.0002), 0.0022, mats["silk_white"], col)

    # Four probe wire breakout coordinates exiting the cable jacket above the gland.
    exit_y = gland_y + 0.0055
    return {
        "yellow": (cx - 0.0026, exit_y, z_mid + 0.0010),
        "blue": (cx - 0.0009, exit_y, z_mid + 0.0010),
        "black": (cx + 0.0009, exit_y, z_mid + 0.0010),
        "brown": (cx + 0.0026, exit_y, z_mid + 0.0010),
    }

def build_power_manager(col, mats):
    # Build Waveshare Solar Power Manager (D) on the right side and return 5V OUT screw points.
    cx, cy = 0.068, 0.056
    pcb_w, pcb_h, pcb_t = 0.056, 0.065, 0.0018
    z_base = 0.0035
    z_top = z_base + pcb_t

    add_box("PM_PCB", (cx, cy, z_base + pcb_t * 0.5), (pcb_w, pcb_h, pcb_t), mats["pcb_blue"], col)
    add_box("PM_Controller_IC", (cx + 0.004, cy + 0.004, z_top + 0.0010), (0.009, 0.009, 0.0020), mats["ic_black"], col)
    add_box("PM_Inductor", (cx + 0.004, cy - 0.011, z_top + 0.0022), (0.010, 0.010, 0.0044), mats["probe_body"], col)

    # 5V OUT green screw terminal block on left edge facing breadboard rows 4 to 6.
    tx = cx - pcb_w * 0.5 + 0.0042
    y_gnd = spec.col_x(spec.COLS - 4)
    y_5v = spec.col_x(spec.COLS - 6)
    y_mid = (y_gnd + y_5v) * 0.5
    add_box("PM_5V_Out_Block", (tx, y_mid, z_top + 0.0048), (0.0076, 0.0124, 0.0096), mats["term_green"], col)
    add_cylinder("PM_Screw_GND", (tx, y_gnd, z_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_cylinder("PM_Screw_5V", (tx, y_5v, z_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_text_label("PM_Lbl_GND", "GND", (tx + 0.0068, y_gnd, z_top + 0.0002), 0.0021, mats["silk_white"], col, "LEFT")
    add_text_label("PM_Lbl_5V", "5V", (tx + 0.0068, y_5v, z_top + 0.0002), 0.0021, mats["silk_white"], col, "LEFT")
    add_text_label("PM_Lbl_5VOut", "5V OUT", (tx + 0.0045, y_5v - 0.0065, z_top + 0.0002), 0.0021, mats["silk_white"], col, "LEFT")

    # USB-C port and SOLAR IN screw terminal block (+ top, GND bottom) on right edge.
    add_box("PM_USBC_Port", (cx + pcb_w * 0.5 - 0.003, cy + 0.014, z_top + 0.0018), (0.007, 0.009, 0.0036), mats["metal"], col)
    sx = cx + pcb_w * 0.5 - 0.0042
    sy = cy - 0.016
    add_box("PM_Solar_Block", (sx, sy, z_top + 0.0048), (0.0076, 0.0124, 0.0096), mats["term_green"], col)
    add_cylinder("PM_Screw_SolPos", (sx, sy + 0.0028, z_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_cylinder("PM_Screw_SolGnd", (sx, sy - 0.0028, z_top + 0.0097), 0.0016, 0.0006, mats["brass"], col)
    add_text_label("PM_Lbl_Solar", "SOLAR IN", (cx + pcb_w * 0.5 - 0.010, sy, z_top + 0.0002), 0.0018, mats["silk_white"], col, "RIGHT")
    add_text_label("PM_Title_1", "POWER MANAGER", (cx, cy + pcb_h * 0.5 + 0.0055, z_top + 0.001), 0.0028, mats["silk_white"], col)
    add_text_label("PM_Title_2", "Waveshare (D)", (cx, cy - pcb_h * 0.5 + 0.0065, z_top + 0.0002), 0.0024, mats["silk_white"], col)

    return {
        "GND": (tx - 0.0038, y_gnd, z_top + 0.0050),
        "5V": (tx - 0.0038, y_5v, z_top + 0.0050),
        "SOLAR_POS": (sx + 0.0038, sy + 0.0028, z_top + 0.0050),
        "SOLAR_GND": (sx + 0.0038, sy - 0.0028, z_top + 0.0050),
    }
