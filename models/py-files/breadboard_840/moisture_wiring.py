# Capacitive moisture sensor (SEN0308), 10k 5-band resistor (G48-H49), and new jumpers.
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

def _build_moisture_sensor(col, mats):
    # Build the DFRobot SEN0308 capacitive moisture sensor blade below the 18650 battery pack.
    cx, cy = 0.160, -0.044
    bw, bh, bt = 0.022, 0.076, 0.0024
    z_mid = 0.0040
    add_box("Moist_PCB_Blade", (cx, cy, z_mid), (bw, bh, bt), mats["probe_body"], col)
    add_box("Moist_Top_Cap", (cx, cy + bh * 0.5 - 0.008, z_mid + 0.0030), (bw + 0.002, 0.018, 0.0080), mats["ic_black"], col)
    for dx in (-0.0045, 0.0045):
        add_box(f"Moist_Pad_{dx:.4f}", (cx + dx, cy - 0.012, z_mid + bt * 0.5 + 0.0002), (0.0045, 0.044, 0.0003), mats["gold"], col)
    add_text_label("Moist_Title", "MOISTURE", (cx, cy + bh * 0.5 + 0.0050, z_mid + 0.0075), 0.0024, mats["silk_white"], col)
    add_text_label("Moist_Sub", "SEN0308 (4-wire)", (cx, cy - bh * 0.5 - 0.0048, z_mid + 0.003), 0.0019, mats["silk_white"], col)

    # Four female DuPont couplers exiting the left side of the moisture sensor collar.
    lx = cx - bw * 0.5 - 0.0075
    exits = {}
    for key, dy, cmat in (
        ("yellow", 0.0045, mats["yellow"]),
        ("black2", 0.0015, mats["black"]),
        ("black1", -0.0015, mats["black"]),
        ("red", -0.0045, mats["red"]),
    ):
        ey = cy + bh * 0.5 - 0.008 + dy
        add_box("Moist_FBoot_" + key, (lx, ey, z_mid + 0.0030), (0.0070, 0.0020, 0.0020), mats["dupont"], col)
        add_box("Moist_FBand_" + key, (lx + 0.0022, ey, z_mid + 0.0030), (0.0018, 0.0022, 0.0022), cmat, col)
        add_wire("Moist_Tail_" + key, [(cx - bw * 0.5, ey, z_mid + 0.0030), (lx + 0.0035, ey, z_mid + 0.0030)], cmat, col, 0.00050)
        exits[key] = (lx - 0.0036, ey, z_mid + 0.0030)
    return exits

def _build_resistor_10k(col, mats):
    # Build a 5-band 10k metal-film resistor (Brown-Black-Black-Red-Brown) from G48 to H49.
    x0, y0 = hole_xy("G", 48)
    x1, y1 = hole_xy("H", 49)
    z_top = spec.BODY_TOP
    z_body = z_top + 0.0048
    p0, p1 = Vector((x0, y0, z_body)), Vector((x1, y1, z_body))
    mid = (p0 + p1) * 0.5
    axis = (p1 - p0).normalized()
    rot = axis.to_track_quat("Z", "Y").to_euler()

    # Silver axial leads from G48 and H49 up into both ends of the resistor body.
    e0 = mid - axis * 0.0030
    e1 = mid + axis * 0.0030
    add_wire("Res10k_Lead_G48", [(x0, y0, z_top - 0.0020), (x0, y0, z_body), tuple(e0)], mats["metal"], col, 0.00030)
    add_wire("Res10k_Lead_H49", [(x1, y1, z_top - 0.0020), (x1, y1, z_body), tuple(e1)], mats["metal"], col, 0.00030)

    # Light-blue metal-film body and 5 color code rings (Br, Bl, Bl, Red, Br).
    add_cylinder("Res10k_Body", tuple(mid), 0.00105, 0.0058, mats["res_blue"], col, rot)
    bands = (("brown", -0.0020), ("black", -0.0011), ("black", -0.0002), ("red", 0.0007), ("brown", 0.0019))
    for idx, (ckey, offset) in enumerate(bands):
        add_cylinder(f"Res10k_Band_{idx + 1}", tuple(mid + axis * offset), 0.00110, 0.00050, mats[ckey], col, rot)

def add_moisture_wiring(wire_col, mats):
    # Build moisture sensor, 10k resistor, all 7 flat jumpers, and 4 moisture leads.
    moist = _build_moisture_sensor(wire_col, mats)
    _build_resistor_10k(wire_col, mats)
    z_top = spec.BODY_TOP

    # Flat solid-core jumpers: yellow H29->H21, white G18->G38 & I44->I51, black H38->H44.
    _, y29 = hole_xy("H", 29)
    _, y21 = hole_xy("H", 21)
    add_solid_jumper("Jumper_Yellow_H29_to_H21", ("H", 29), ("H", 21), [(-0.0101, y29), (-0.0101, y21)], 0.0014, mats["yellow"], wire_col, mats)

    _, y18 = hole_xy("G", 18)
    _, y38 = hole_xy("G", 38)
    add_solid_jumper("Jumper_White_G18_to_G38", ("G", 18), ("G", 38), [(-0.0052, y18), (-0.0052, y38)], 0.0014, mats["white"], wire_col, mats)

    _, y44 = hole_xy("I", 44)
    _, y51 = hole_xy("I", 51)
    add_solid_jumper("Jumper_White_I44_to_I51", ("I", 44), ("I", 51), [(-0.0125, y44), (-0.0125, y51)], 0.0014, mats["white"], wire_col, mats)

    add_solid_jumper("Jumper_Black_H38_to_H44", ("H", 38), ("H", 44), [(-0.0101, y38), (-0.0101, y44)], 0.0014, mats["black"], wire_col, mats)

    # Flat solid-core blue jumpers: F38->H48, G38->F62, G44->G49.
    _, y48 = hole_xy("H", 48)
    _, y49 = hole_xy("G", 49)
    _, y62 = hole_xy("F", 62)
    add_solid_jumper("Jumper_Blue_F38_to_H48", ("F", 38), ("H", 48), [(-0.0038, y38), (-0.0038, y48)], 0.0014, mats["blue"], wire_col, mats)
    add_solid_jumper("Jumper_Blue_G38_to_F62", ("G", 38), ("F", 62), [(-0.0020, y38), (-0.0020, y62)], 0.0024, mats["blue"], wire_col, mats)
    add_solid_jumper("Jumper_Blue_G44_to_G49", ("G", 44), ("G", 49), [(-0.0052, y44), (-0.0052, y49)], 0.0014, mats["blue"], wire_col, mats)

    # 1. Yellow M-to-M: F21 to moisture sensor yellow female wire.
    p_f21 = add_breadboard_pin_plug("Plug_F21", "F", 21, wire_col, mats, mats["yellow"])
    add_wire("Wire_Yellow_F21_to_Moist", [
        p_f21, (0.016, 0.022, z_top + 0.016), (0.088, 0.016, z_top + 0.010), (0.124, -0.004, 0.011), moist["yellow"],
    ], mats["yellow"], wire_col)

    # 2. Black M-to-M: A44 to moisture sensor black female wire #2.
    p_a44 = add_breadboard_pin_plug("Plug_A44", "A", 44, wire_col, mats, mats["black"])
    add_wire("Wire_Black_A44_to_Moist", [
        p_a44, (0.032, -0.029, z_top + 0.012), (0.098, -0.026, 0.011), moist["black2"],
    ], mats["black"], wire_col)

    # 3. White M-to-M: H51 to moisture sensor black female wire #1.
    p_h51 = add_breadboard_pin_plug("Plug_H51", "H", 51, wire_col, mats, mats["white"])
    add_wire("Wire_White_H51_to_Moist", [
        p_h51, (0.016, -0.042, z_top + 0.016), (0.088, -0.034, 0.011), (0.124, -0.022, 0.010), moist["black1"],
    ], mats["white"], wire_col)

    # 4. B61 jumper to red F-to-M to moisture sensor red female wire (routed cleanly above legend).
    p_b61 = add_breadboard_pin_plug("Plug_B61", "B", 61, wire_col, mats, mats["red"])
    add_wire("Wire_Red_B61_to_Moist", [
        p_b61, (0.032, -0.060, z_top + 0.012), (0.038, -0.043, 0.011), (0.118, -0.038, 0.011), moist["red"],
    ], mats["red"], wire_col)

    # 5-6. Male-to-male DuPont wires: blue B54->G53 and green D55->I54.
    p_b54 = add_breadboard_pin_plug("Plug_B54", "B", 54, wire_col, mats, mats["blue"])
    p_g53 = add_breadboard_pin_plug("Plug_G53", "G", 53, wire_col, mats, mats["blue"])
    add_wire("Wire_Blue_MM_B54_to_G53", [
        p_b54, (0.006, p_b54[1] + 0.002, z_top + 0.015), (-0.002, p_g53[1] + 0.002, z_top + 0.015), p_g53,
    ], mats["blue"], wire_col)

    p_d55 = add_breadboard_pin_plug("Plug_D55", "D", 55, wire_col, mats, mats["green"])
    p_i54 = add_breadboard_pin_plug("Plug_I54", "I", 54, wire_col, mats, mats["green"])
    add_wire("Wire_Green_MM_D55_to_I54", [
        p_d55, (0.002, p_d55[1] - 0.002, z_top + 0.016), (-0.006, p_i54[1] - 0.002, z_top + 0.016), p_i54,
    ], mats["green"], wire_col)
