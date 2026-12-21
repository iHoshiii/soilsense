# DS18B20 temperature sensor adapter (E2-E4), waterproof probe, and right-side wires.
import math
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

def _build_ds18b20_adapter(wire_col, mats):
    # Plug the DS18B20 terminal adapter directly into E2 (DAT), E3 (VCC), E4 (GND).
    x_e, y_dat = hole_xy("E", 2)
    _, y_vcc = hole_xy("E", 3)
    _, y_gnd = hole_xy("E", 4)
    z_top = spec.BODY_TOP

    # Three direct header pins plugged into E2, E3, E4 with black pin header shroud.
    for pname, py in (("DAT", y_dat), ("VCC", y_vcc), ("GND", y_gnd)):
        add_box("Temp_Pin_" + pname, (x_e, py, z_top - 0.0005), (0.0006, 0.0006, 0.0040), mats["metal"], wire_col)
    add_box("Temp_Header_Base", (x_e, y_vcc, z_top + 0.0014), (0.0024, 0.0076, 0.0026), mats["dupont"], wire_col)

    # Compact upright green/dark adapter PCB standing on E2-E4 so C2, A3, A4 stay unobstructed.
    z_pcb = z_top + 0.0085
    add_box("Temp_Adapter_PCB", (x_e + 0.0004, y_vcc, z_pcb), (0.0016, 0.0118, 0.0120), mats["pcb_blue"], wire_col)
    add_box("Temp_Pullup_Res", (x_e - 0.0008, y_vcc, z_pcb - 0.0020), (0.0008, 0.0032, 0.0014), mats["ic_black"], wire_col)

    # 3-pin green screw terminal block mounted along the adapter face (DAT, VCC, GND).
    tx = x_e + 0.0026
    tz = z_pcb + 0.0018
    add_box("Temp_Term_Block", (tx, y_vcc, tz), (0.0038, 0.0098, 0.0068), mats["term_green"], wire_col)
    for pname, py in (("DAT", y_dat), ("VCC", y_vcc), ("GND", y_gnd)):
        add_cylinder("Temp_Screw_" + pname, (tx, py, tz + 0.0035), 0.0009, 0.0005, mats["brass"], wire_col)
    add_text_label("Temp_Lbl_PCB", "DS18B20", (tx, y_dat + 0.0068, tz + 0.0038), 0.0018, mats["silk_white"], wire_col)

    ex = tx + 0.0019
    return {
        "DAT": (ex, y_dat, tz),
        "VCC": (ex, y_vcc, tz),
        "GND": (ex, y_gnd, tz),
    }

def _build_ds18b20_probe(wire_col, mats):
    # Model the waterproof stainless-steel DS18B20 probe cleanly below the Power Manager.
    cx, cy = 0.068, -0.012
    z_mid = 0.0050
    tube_len = 0.044
    add_cylinder("DS18B20_Steel_Cap", (cx + 0.006, cy, z_mid), 0.0032, tube_len, mats["steel"], wire_col, (0.0, math.pi * 0.5, 0.0))
    add_cylinder("DS18B20_Heatshrink", (cx - 0.020, cy, z_mid), 0.0035, 0.012, mats["probe_body"], wire_col, (0.0, math.pi * 0.5, 0.0))
    add_text_label("DS18B20_Title", "DS18B20 TEMP PROBE", (cx, cy + 0.0085, z_mid + 0.0036), 0.0024, mats["silk_white"], wire_col)
    add_text_label("DS18B20_Sub", "Yel=DAT  Red=VCC  Blk=GND", (cx, cy - 0.0085, z_mid + 0.0036), 0.0018, mats["silk_white"], wire_col)

    ex = cx - 0.026
    return {
        "yellow": (ex, cy + 0.0014, z_mid),
        "red": (ex, cy, z_mid),
        "black": (ex, cy - 0.0014, z_mid),
    }

def add_temp_sensor_wiring(wire_col, mats):
    # Add DS18B20 adapter, probe leads, blue/white jumpers, and white M-M A4 to D18.
    term = _build_ds18b20_adapter(wire_col, mats)
    probe = _build_ds18b20_probe(wire_col, mats)
    z_top = spec.BODY_TOP

    # Probe 3-wire cable to DS18B20 screw terminal: yellow->DAT, red->VCC, black->GND.
    probe_routes = (
        ("Temp_Yellow_to_DAT", "yellow", "DAT", 0.0315, 0.0185),
        ("Temp_Red_to_VCC", "red", "VCC", 0.0335, 0.0170),
        ("Temp_Black_to_GND", "black", "GND", 0.0355, 0.0155),
    )
    for wname, ckey, tkey, x_lane, z_lift in probe_routes:
        p0 = probe[ckey]
        p1 = term[tkey]
        add_wire(wname, [
            p0,
            (x_lane + 0.004, p0[1] + 0.008, 0.009),
            (x_lane, 0.022, z_top + 0.010),
            (x_lane, p1[1] - 0.006, z_top + z_lift),
            (p1[0] + 0.006, p1[1], p1[2] + 0.003),
            p1,
        ], mats[ckey], wire_col, radius=0.00055)

    # Flat solid-core blue jumper: C2 to B35.
    _, y_c2 = hole_xy("C", 2)
    _, y_b35 = hole_xy("B", 35)
    add_solid_jumper("Jumper_Blue_C2_to_B35", ("C", 2), ("B", 35), [
        (0.0102, y_c2),
        (0.0102, y_b35),
    ], 0.0014, mats["blue"], wire_col, mats)

    # Flat solid-core white jumper: C18 to C38.
    _, y_c18 = hole_xy("C", 18)
    _, y_c38 = hole_xy("C", 38)
    add_solid_jumper("Jumper_White_C18_to_C38", ("C", 18), ("C", 38), [
        (0.0076, y_c18),
        (0.0076, y_c38),
    ], 0.0014, mats["white"], wire_col, mats)

    # Flexible white male-to-male DuPont wire: A4 to D18.
    p_a4 = add_breadboard_pin_plug("Plug_A4", "A", 4, wire_col, mats, mats["white"])
    p_d18 = add_breadboard_pin_plug("Plug_D18", "D", 18, wire_col, mats, mats["white"])
    add_wire("Wire_White_MM_A4_to_D18", [
        p_a4,
        (p_a4[0] + 0.002, p_a4[1] - 0.005, z_top + 0.0155),
        (0.0155, 0.054, z_top + 0.0165),
        (0.0115, 0.042, z_top + 0.0155),
        (p_d18[0] + 0.002, p_d18[1] + 0.002, z_top + 0.0140),
        p_d18,
    ], mats["white"], wire_col)
