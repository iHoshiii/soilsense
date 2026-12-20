# SPI microSD card module (5V VCC, GND, CS->D13, SCK->D18, MISO->D19, MOSI->D23).
from breadboard_840 import spec
from breadboard_840.wire_utils import add_box, add_text_label, add_wire, hole_xy
from .rail_utils import add_flat_jumper_xy, add_rail_plug, add_term_plug, rail_xy

def build_sd_card_board(cx, cy, z_base, col, mats, prefix="SD", header_left=True):
    # Build a 5V Catalex-style SPI microSD card module with metal card slot, LDO, and LVC125A buffer.
    bw, bh, bt = 0.036, 0.024, 0.0016
    z_top = z_base + bt
    add_box(prefix + "_PCB", (cx, cy, z_base + bt * 0.5), (bw, bh, bt), mats["pcb_blue"], col)
    cage_dx = 0.006 if header_left else -0.006
    add_box(prefix + "_Cage", (cx + cage_dx, cy, z_top + 0.0014), (0.015, 0.014, 0.0028), mats["metal"], col)
    card_dx = 0.0145 if header_left else -0.0145
    add_box(prefix + "_Card", (cx + card_dx, cy, z_top + 0.0011), (0.006, 0.011, 0.0010), mats["probe_body"], col)
    ic_dx = -0.006 if header_left else 0.006
    add_box(prefix + "_LVC125", (cx + ic_dx, cy + 0.004, z_top + 0.0008), (0.005, 0.006, 0.0016), mats["ic_black"], col)
    add_box(prefix + "_LDO", (cx + ic_dx, cy - 0.005, z_top + 0.0008), (0.004, 0.005, 0.0016), mats["ic_black"], col)

    add_text_label(prefix + "_Lbl1", "microSD", (cx + cage_dx, cy + 0.0015, z_top + 0.0030), 0.0020, mats["ic_black"], col)
    add_text_label(prefix + "_Lbl2", "SPI (5V)", (cx + cage_dx, cy - 0.0028, z_top + 0.0030), 0.0016, mats["ic_black"], col)

    # 6-pin male header + female DuPont boots on the left edge facing the breadboard.
    hx = cx - bw * 0.5 if header_left else cx + bw * 0.5
    sign = -1.0 if header_left else 1.0
    pin_order = (
        ("MOSI", "orange"),
        ("MISO", "green"),
        ("SCK", "yellow"),
        ("CS", "violet"),
        ("GND", "black"),
        ("VCC", "red"),
    )
    add_box(prefix + "_HdrBase", (hx - sign * 0.0014, cy, z_top + 0.0013), (0.0024, 0.0156, 0.0026), mats["dupont"], col)
    exits = {}
    for idx, (pname, ckey) in enumerate(pin_order):
        py = cy + (2.5 - idx) * spec.PITCH
        add_box(f"{prefix}_Pin_{pname}", (hx + sign * 0.0024, py, z_top + 0.0013), (0.0052, 0.0006, 0.0006), mats["metal"], col)
        add_box(f"{prefix}_FBoot_{pname}", (hx + sign * 0.0062, py, z_top + 0.0013), (0.0066, 0.0020, 0.0020), mats["dupont"], col)
        add_box(f"{prefix}_FBand_{pname}", (hx + sign * 0.0086, py, z_top + 0.0013), (0.0016, 0.0022, 0.0022), mats[ckey], col)
        exits[pname] = (hx + sign * 0.0096, py, z_top + 0.0013)
    return exits

def wire_sd_card_clean(wire_col, mats):
    # Place microSD module at bottom-right (empty bay) and route all 6 verified SPI + 5V/GND wires.
    sd = build_sd_card_board(0.072, -0.068, 0.0035, wire_col, mats, prefix="Clean_SD", header_left=True)
    z_top = spec.BODY_TOP

    # SPI signals: MOSI->D23(C25), MISO->D19(C30), SCK->D18(C31), CS->D13(H37) via clean rows 56-59.
    spi_routes = (
        ("MOSI", "orange", 56, ("C", 25), 0.0066, 0.0014),
        ("MISO", "green", 57, ("C", 30), 0.0082, 0.0022),
        ("SCK", "yellow", 58, ("C", 31), 0.0098, 0.0030),
        ("CS", "violet", 59, ("H", 37), -0.0038, 0.0022),
    )
    for pname, ckey, row_n, esp_pin, x_lane, z_clr in spi_routes:
        p_in = add_term_plug("Clean_SD_" + pname, "A", row_n, wire_col, mats, mats[ckey])
        add_wire("Clean_W_SD_" + pname, [
            p_in, (0.032, p_in[1], z_top + 0.011), (sd[pname][0] - 0.005, sd[pname][1], 0.009), sd[pname],
        ], mats[ckey], wire_col)
        _, y_src = hole_xy("E", row_n)
        _, y_dst = hole_xy(*esp_pin)
        add_flat_jumper_xy(
            "Clean_Jmp_SD_" + pname,
            f"E{row_n}", hole_xy("E", row_n),
            f"{esp_pin[0]}{esp_pin[1]}", hole_xy(*esp_pin),
            [(x_lane, y_src), (x_lane, y_dst)], z_clr, mats[ckey], wire_col, mats,
        )

    # GND -> RIGHT - rail (R-60); VCC -> LEFT + 5V rail (L+61) via row 61 bridge.
    p_gnd = add_rail_plug("Clean_SD_GND", "R", "-", 60, wire_col, mats, mats["black"])
    add_wire("Clean_W_SD_GND", [p_gnd, (0.034, p_gnd[1], 0.011), sd["GND"]], mats["black"], wire_col)

    p_vcc = add_term_plug("Clean_SD_VCC", "A", 61, wire_col, mats, mats["red"])
    add_wire("Clean_W_SD_VCC", [p_vcc, (0.034, p_vcc[1], 0.011), sd["VCC"]], mats["red"], wire_col)
    add_flat_jumper_xy("Clean_SD_5V_Bus", "E61", hole_xy("E", 61), "L+61", rail_xy("L", "+", 61), [], 0.0014, mats["red"], wire_col, mats)
