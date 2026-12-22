# SPI microSD card module (5V) and 6V/10W solar panel wiring for breadboard_840.blend.
from . import spec
from .jumper_mesh import add_solid_jumper
from .wire_utils import add_box, add_breadboard_pin_plug, add_text_label, add_wire, hole_xy
from clean_wiring.sd_module import build_sd_card_board
from enclosure_v2.solar_and_wires import build_solar_panel

def add_sd_and_solar_wiring(wire_col, mats, pm):
    # 1. 5V SPI microSD module at bottom-right (below DS18B20, left of moisture sensor).
    sd = build_sd_card_board(0.072, -0.068, 0.0035, wire_col, mats, prefix="BB840_SD", header_left=True)
    z_top = spec.BODY_TOP

    # Route MOSI(D23=C25), MISO(D19=C30), SCK(D18=C31), CS(D13=H37) via free rows 56, 57, 58, 60.
    spi_routes = (
        ("MOSI", "orange", 56, ("C", 25), 0.0076, 0.0014),
        ("MISO", "green", 57, ("C", 30), 0.0092, 0.0022),
        ("SCK", "yellow", 58, ("C", 31), 0.0108, 0.0030),
        ("CS", "violet", 60, ("H", 37), 0.0050, 0.0024),
    )
    for pname, ckey, row_n, esp_pin, x_lane, z_clr in spi_routes:
        p_in = add_breadboard_pin_plug("Plug_SD_" + pname, "A", row_n, wire_col, mats, mats[ckey])
        add_wire("Wire_SD_" + pname, [
            p_in, (0.030, p_in[1], z_top + 0.011), (sd[pname][0] - 0.005, sd[pname][1], 0.009), sd[pname],
        ], mats[ckey], wire_col)
        _, y_src = hole_xy("E", row_n)
        _, y_dst = hole_xy(*esp_pin)
        add_solid_jumper(
            "Jumper_SD_" + pname, ("E", row_n), esp_pin,
            [(x_lane, y_src), (x_lane, y_dst)], z_clr, mats[ckey], wire_col, mats,
        )

    # microSD GND -> row 62 right -> D44 (common GND); microSD VCC -> row 63 right -> H39 (5V VIN).
    p_gnd = add_breadboard_pin_plug("Plug_SD_GND", "A", 62, wire_col, mats, mats["black"])
    add_wire("Wire_SD_GND", [p_gnd, (0.032, p_gnd[1], 0.011), sd["GND"]], mats["black"], wire_col)
    _, y62 = hole_xy("E", 62)
    _, y44 = hole_xy("D", 44)
    add_solid_jumper("Jumper_SD_GND", ("E", 62), ("D", 44), [(0.0058, y62), (0.0058, y44)], 0.0014, mats["black"], wire_col, mats)

    p_vcc = add_breadboard_pin_plug("Plug_SD_VCC", "A", 63, wire_col, mats, mats["red"])
    add_wire("Wire_SD_VCC", [p_vcc, (0.032, p_vcc[1], 0.011), sd["VCC"]], mats["red"], wire_col)
    _, y63 = hole_xy("E", 63)
    _, y39 = hole_xy("H", 39)
    add_solid_jumper("Jumper_SD_5V", ("E", 63), ("H", 39), [(0.0042, y63), (0.0042, y39)], 0.0032, mats["red"], wire_col, mats)

    # 2. Solar Panel (6V/10W) placed right of battery pack -> Power Manager SOLAR IN (+ red, GND black).
    solar = build_solar_panel(0.244, 0.010, 0.0020, 0.072, 0.114, wire_col, mats, prefix="BB840_Solar")
    s_pos = pm["SOLAR_POS"]
    s_gnd = pm["SOLAR_GND"]
    add_wire("Wire_Solar_Red_Pos", [
        solar["pos"], (0.198, 0.014, 0.007), (0.194, 0.012, 0.008),
        (0.112, 0.012, 0.009), (s_pos[0] + 0.006, s_pos[1], s_pos[2] + 0.003), s_pos,
    ], mats["red"], wire_col, 0.00075)
    add_wire("Wire_Solar_Black_GND", [
        solar["gnd"], (0.198, 0.006, 0.007), (0.194, 0.006, 0.008),
        (0.112, 0.006, 0.009), (s_gnd[0] + 0.006, s_gnd[1], s_gnd[2] + 0.003), s_gnd,
    ], mats["black"], wire_col, 0.00075)
    add_text_label("BB840_Solar_Lbl2", "Red=+  Blk=GND -> SOLAR IN", (0.244, -0.054, 0.0075), 0.0019, mats["silk_white"], wire_col)
