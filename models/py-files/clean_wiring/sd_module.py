# SPI microSD card module (5V VCC, GND, CS->D13, SCK->D18, MISO->D19, MOSI->D23).
from breadboard_840 import spec
from breadboard_840.wire_utils import add_box, add_text_label, hole_xy
from .rail_utils import add_flat_jumper_xy, claim_hole, rail_xy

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

def _build_sd_card_direct(wire_col, mats):
    # Mount the 5V SPI microSD PCB directly into holes A56..A61 (CS, SCK, MOSI, MISO, VCC, GND).
    pin_rows = (
        (56, "CS"),
        (57, "SCK"),
        (58, "MOSI"),
        (59, "MISO"),
        (60, "VCC"),
        (61, "GND"),
    )
    x_a, y_first = hole_xy("A", 56)
    _, y_last = hole_xy("A", 61)
    cy = (y_first + y_last) * 0.5
    z_top = spec.BODY_TOP

    # Claim A56..A61 and place 90-degree vertical pins + black header spacer on top of column A.
    for row_n, pname in pin_rows:
        claim_hole(f"A{row_n}", "Clean_SD_" + pname)
        _, py = hole_xy("A", row_n)
        add_box(f"Clean_SD_VPin_{pname}", (x_a, py, z_top + 0.0011), (0.0006, 0.0006, 0.0064), mats["metal"], wire_col)
        add_box(f"Clean_SD_HPin_{pname}", (x_a + 0.0014, py, z_top + 0.0040), (0.0032, 0.0006, 0.0006), mats["metal"], wire_col)
    add_box("Clean_SD_HdrSpacer", (x_a, cy, z_top + 0.0013), (0.0024, 0.0156, 0.0026), mats["dupont"], wire_col)

    # Position the blue PCB extending right from column A, raised 3.4 mm clear of rail jumpers below.
    bw, bh, bt = 0.036, 0.024, 0.0016
    z_base = z_top + 0.0034
    z_pcb_top = z_base + bt
    cx = x_a + 0.0020 + bw * 0.5
    add_box("Clean_SD_PCB", (cx, cy, z_base + bt * 0.5), (bw, bh, bt), mats["pcb_blue"], wire_col)
    add_box("Clean_SD_Cage", (cx + 0.006, cy, z_pcb_top + 0.0014), (0.015, 0.014, 0.0028), mats["metal"], wire_col)
    add_box("Clean_SD_LVC125", (cx - 0.006, cy + 0.004, z_pcb_top + 0.0008), (0.005, 0.006, 0.0016), mats["ic_black"], wire_col)
    add_box("Clean_SD_LDO", (cx - 0.006, cy - 0.005, z_pcb_top + 0.0008), (0.004, 0.005, 0.0016), mats["ic_black"], wire_col)
    add_text_label("Clean_SD_Lbl1", "microSD", (cx + 0.006, cy + 0.0015, z_pcb_top + 0.0030), 0.0020, mats["ic_black"], wire_col)
    add_text_label("Clean_SD_Lbl2", "SPI (5V)", (cx + 0.006, cy - 0.0028, z_pcb_top + 0.0030), 0.0016, mats["ic_black"], wire_col)

def wire_sd_card_clean(wire_col, mats):
    # Direct-pin microSD into A56..A61 and route verified bench SPI, 5V, and GND flat jumpers.
    _build_sd_card_direct(wire_col, mats)

    # Bench pin order at A56..A61: CS(red)->D13, SCK(green)->D18, MOSI(red)->D23, MISO(green)->D19.
    spi_routes = (
        ("CS", "red", 56, ("H", 37), -0.0052, 0.0030),
        ("SCK", "green", 57, ("C", 31), 0.0064, 0.0016),
        ("MOSI", "red", 58, ("C", 25), 0.0080, 0.0024),
        ("MISO", "green", 59, ("C", 30), 0.0096, 0.0032),
    )
    for pname, ckey, row_n, esp_pin, x_lane, z_clr in spi_routes:
        _, y_src = hole_xy("E", row_n)
        _, y_dst = hole_xy(*esp_pin)
        add_flat_jumper_xy(
            "Clean_Jmp_SD_" + pname,
            f"E{row_n}", hole_xy("E", row_n),
            f"{esp_pin[0]}{esp_pin[1]}", hole_xy(*esp_pin),
            [(x_lane, y_src), (x_lane, y_dst)], z_clr, mats[ckey], wire_col, mats,
        )

    # VCC at A60 -> E60 to L+60 (5V rail, red) and GND at A61 -> B61 to R-61 (GND rail, black).
    add_flat_jumper_xy(
        "Clean_SD_5V_Bus",
        "E60", hole_xy("E", 60),
        "L+60", rail_xy("L", "+", 60),
        [], 0.0014, mats["red"], wire_col, mats,
    )
    _, y61 = hole_xy("B", 61)
    add_flat_jumper_xy(
        "Clean_SD_GND_Bus",
        "B61", hole_xy("B", 61),
        "R-61", rail_xy("R", "-", 61),
        [(0.0128, y61 - 0.0011), (0.0224, y61 - 0.0011)], 0.0014, mats["black"], wire_col, mats,
    )
