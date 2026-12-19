# Direct-mount 0.96" SSD1306 OLED (J51-J54), SEN0161 pH sensor, 2 resistors, and new jumpers.
import math
from mathutils import Vector
from . import spec
from .jumper_mesh import add_solid_jumper
from .wire_utils import (
    add_box,
    add_breadboard_pin_plug,
    add_cylinder,
    add_text_label,
    add_wire,
    hole_xy,
)

def _build_oled_direct(col, mats):
    # Mount the 0.96" SSD1306 OLED male header directly into J51(GND), J52(VCC), J53(SCL), J54(SDA).
    x_j, y51 = hole_xy("J", 51)
    _, y52 = hole_xy("J", 52)
    _, y53 = hole_xy("J", 53)
    _, y54 = hole_xy("J", 54)
    ymid = (y51 + y54) * 0.5
    z_top = spec.BODY_TOP

    for pname, py in (("GND", y51), ("VCC", y52), ("SCL", y53), ("SDA", y54)):
        add_box("OLED_Pin_" + pname, (x_j, py, z_top + 0.0016), (0.0006, 0.0006, 0.0068), mats["metal"], col)
    add_box("OLED_Hdr_Shroud", (x_j, ymid, z_top + 0.0030), (0.0024, 0.0102, 0.0025), mats["dupont"], col)

    # Dark-blue 27x27 mm OLED PCB extending left over the power rail so rows I..F remain clear.
    pcb_w, pcb_h, pcb_t = 0.027, 0.027, 0.0016
    cx = x_j - pcb_w * 0.5 + 0.0024
    z_pcb = z_top + 0.0052
    add_box("OLED_PCB", (cx, ymid, z_pcb), (pcb_w, pcb_h, pcb_t), mats["pcb_blue"], col)
    add_box("OLED_Glass", (cx - 0.0012, ymid, z_pcb + 0.0014), (0.0195, 0.0240, 0.0014), mats["oled_glass"], col)
    add_text_label("OLED_Txt_1", "OLED", (cx - 0.0012, ymid + 0.0040, z_pcb + 0.0023), 0.0030, mats["oled_cyan"], col)
    add_text_label("OLED_Txt_2", "SSD1306", (cx - 0.0012, ymid - 0.0015, z_pcb + 0.0023), 0.0021, mats["oled_cyan"], col)
    add_text_label("OLED_Txt_3", "J51-J54", (cx - 0.0012, ymid - 0.0062, z_pcb + 0.0023), 0.0018, mats["silk_white"], col)

def _build_ph_sensor(col, mats):
    # Build the DFRobot SEN0161 pH interface board and BNC pH electrode at bottom-left.
    cx, cy = -0.078, -0.072
    bw, bh, bt = 0.036, 0.026, 0.0018
    z_base = 0.0036
    z_top = z_base + bt
    add_box("PH_PCB", (cx, cy, z_base + bt * 0.5), (bw, bh, bt), mats["probe_body"], col)
    add_box("PH_Trimpot", (cx + 0.004, cy + 0.005, z_top + 0.0028), (0.0085, 0.0045, 0.0056), mats["btn_blue"], col)
    add_cylinder("PH_BNC_Jack", (cx - bw * 0.5 - 0.006, cy, z_top + 0.0042), 0.0048, 0.012, mats["metal"], col, (0.0, math.pi * 0.5, 0.0))
    add_cylinder("PH_Probe_Body", (cx - bw * 0.5 - 0.024, cy, z_top + 0.0042), 0.0044, 0.024, mats["ic_black"], col, (0.0, math.pi * 0.5, 0.0))
    add_text_label("PH_Title", "pH BOARD", (cx + 0.001, cy - 0.0035, z_top + 0.0003), 0.0023, mats["silk_white"], col)
    add_text_label("PH_Sub", "SEN0161", (cx + 0.001, cy - 0.0082, z_top + 0.0003), 0.0018, mats["silk_white"], col)

    # 3-pin gravity female leads exiting the right edge: + (red), - (black), A (blue).
    rx = cx + bw * 0.5 + 0.0055
    exits = {}
    for key, dy, cmat in (("pos", 0.0042, mats["red"]), ("gnd", 0.0, mats["black"]), ("sig", -0.0042, mats["blue"])):
        ey = cy + dy
        add_box("PH_FBoot_" + key, (rx, ey, z_top + 0.0018), (0.0068, 0.0020, 0.0020), mats["dupont"], col)
        add_box("PH_FBand_" + key, (rx - 0.0022, ey, z_top + 0.0018), (0.0018, 0.0022, 0.0022), cmat, col)
        exits[key] = (rx + 0.0035, ey, z_top + 0.0018)
    return exits

def _add_axial_resistor(prefix, pin_a, pin_b, band_keys, z_off, col, mats):
    # Build a 5-band light-blue metal-film axial resistor between two breadboard holes.
    x0, y0 = hole_xy(*pin_a)
    x1, y1 = hole_xy(*pin_b)
    z_top = spec.BODY_TOP
    z_body = z_top + z_off
    p0, p1 = Vector((x0, y0, z_body)), Vector((x1, y1, z_body))
    mid = (p0 + p1) * 0.5
    axis = (p1 - p0).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()
    add_wire(prefix + "_LeadA", [(x0, y0, z_top - 0.0020), (x0, y0, z_body), tuple(mid - axis * 0.0026)], mats["metal"], col, 0.00028)
    add_wire(prefix + "_LeadB", [(x1, y1, z_top - 0.0020), (x1, y1, z_body), tuple(mid + axis * 0.0026)], mats["metal"], col, 0.00028)
    add_cylinder(prefix + "_Body", tuple(mid), 0.00095, 0.0052, mats["res_blue"], col, rot)
    for idx, (ckey, off) in enumerate(zip(band_keys, (-0.0018, -0.0010, -0.0002, 0.0006, 0.0017))):
        add_cylinder(f"{prefix}_Band_{idx + 1}", tuple(mid + axis * off), 0.00100, 0.00044, mats[ckey], col, rot)

def add_ph_and_oled_wiring(wire_col, mats):
    # Build OLED, pH board, both resistors, 6 flat jumpers, and 3 pH sensor leads.
    _build_oled_direct(wire_col, mats)
    ph = _build_ph_sensor(wire_col, mats)
    z_top = spec.BODY_TOP

    # Two 5-band resistors: Br-Bl-Bl-Red-Br (H61->H62) and Br-Br-Bl-Bl-Br (G61->G60).
    _add_axial_resistor("Res_H61_H62", ("H", 61), ("H", 62), ("brown", "black", "black", "red", "brown"), 0.0044, wire_col, mats)
    _add_axial_resistor("Res_G61_G60", ("G", 61), ("G", 60), ("brown", "brown", "black", "black", "brown"), 0.0058, wire_col, mats)

    # Flat solid-core jumpers on right and center lanes.
    _, y40 = hole_xy("A", 40)
    _, y59 = hole_xy("A", 59)
    add_solid_jumper("Jumper_Red_A40_to_A59", ("A", 40), ("A", 59), [(0.0152, y40), (0.0152, y59)], 0.0014, mats["red"], wire_col, mats)
    _, y39 = hole_xy("C", 39)
    _, y49 = hole_xy("B", 49)
    add_solid_jumper("Jumper_Red_C39_to_B49", ("C", 39), ("B", 49), [(0.0076, y39), (0.0076, y49)], 0.0014, mats["red"], wire_col, mats)
    _, y38 = hole_xy("B", 38)
    _, y44 = hole_xy("B", 44)
    add_solid_jumper("Jumper_Black_B38_to_B44", ("B", 38), ("B", 44), [(0.0126, y38), (0.0126, y44)], 0.0014, mats["black"], wire_col, mats)
    _, y52 = hole_xy("I", 52)
    add_solid_jumper("Jumper_Black_D59_to_I52", ("D", 59), ("I", 52), [(0.0014, y59), (0.0014, y52)], 0.0024, mats["black"], wire_col, mats)
    _, y26 = hole_xy("D", 26)
    _, y54 = hole_xy("D", 54)
    add_solid_jumper("Jumper_Blue_D26_to_D54", ("D", 26), ("D", 54), [(0.0052, y26), (0.0052, y54)], 0.0014, mats["blue"], wire_col, mats)
    _, y55 = hole_xy("C", 55)
    _, y29 = hole_xy("D", 29)
    add_solid_jumper("Jumper_Green_C55_to_D29", ("C", 55), ("D", 29), [(0.0092, y55), (0.0092, y29)], 0.0024, mats["green"], wire_col, mats)

    # External pH leads: low-profile jumpers exiting under the ESP32 from F39 (+) and F38 (-) to F-M couplers.
    x_f39, y_f39 = hole_xy("F", 39)
    x_f38, y_f38 = hole_xy("F", 38)
    z_under = z_top + 0.0032
    add_wire("Wire_Red_F39_to_PH_Pos", [
        (x_f39, y_f39, z_top - 0.0020), (x_f39, y_f39, z_under),
        (x_f39, y_f39 - 0.0075, z_under), (-0.022, -0.028, z_top + 0.0045),
        (-0.044, ph["pos"][1], 0.009), ph["pos"],
    ], mats["red"], wire_col, radius=0.00055)

    add_wire("Wire_White_F38_to_PH_GND", [
        (x_f38, y_f38, z_top - 0.0020), (x_f38, y_f38, z_under + 0.0012),
        (x_f38 - 0.002, y_f39 - 0.0095, z_under + 0.0012), (-0.025, -0.032, z_top + 0.0055),
        (-0.046, ph["gnd"][1], 0.010), ph["gnd"],
    ], mats["white"], wire_col, radius=0.00055)

    p_j62 = add_breadboard_pin_plug("Plug_J62", "J", 62, wire_col, mats, mats["blue"])
    add_wire("Wire_Blue_J62_to_PH_Sig", [
        p_j62, (-0.028, -0.076, z_top + 0.012), (-0.046, ph["sig"][1], 0.010), ph["sig"],
    ], mats["blue"], wire_col)
