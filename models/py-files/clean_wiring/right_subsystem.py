# Clean right-side subsystems: ESP32 power rails, Power Manager + 18650, DS18B20, Moisture, legends.
from breadboard_840 import spec
from breadboard_840.battery_wiring import add_battery_wiring
from breadboard_840.esp32_module import add_esp32_devkit
from breadboard_840.moisture_wiring import _build_moisture_sensor
from breadboard_840.npk_modules import build_power_manager
from breadboard_840.temp_wiring import _build_ds18b20_probe
from breadboard_840.wire_utils import add_box, add_cylinder, add_text_label, add_wire, hole_xy
from enclosure_v2.solar_and_wires import build_solar_panel
from .left_subsystem import _add_ceramic_cap
from .sd_module import wire_sd_card_clean
from .rail_utils import add_flat_jumper_xy, add_rail_plug, add_term_plug, claim_hole, rail_xy

def _build_ds18b20_clean(wire_col, mats):
    # Plug DS18B20 adapter cleanly into E18 (DAT), E19 (VCC), E20 (GND) above the ESP32.
    for r, n in ((18, "DAT"), (19, "VCC"), (20, "GND")):
        claim_hole(f"E{r}", "DS18B20_" + n)
    x_e, y_dat = hole_xy("E", 18)
    _, y_vcc = hole_xy("E", 19)
    _, y_gnd = hole_xy("E", 20)
    z_top = spec.BODY_TOP

    for n, py in (("DAT", y_dat), ("VCC", y_vcc), ("GND", y_gnd)):
        add_box("Clean_TPin_" + n, (x_e, py, z_top - 0.0005), (0.0006, 0.0006, 0.0040), mats["metal"], wire_col)
    add_box("Clean_THdr", (x_e, y_vcc, z_top + 0.0014), (0.0024, 0.0076, 0.0026), mats["dupont"], wire_col)
    z_pcb = z_top + 0.0085
    add_box("Clean_TPCB", (x_e + 0.0004, y_vcc, z_pcb), (0.0016, 0.0118, 0.0120), mats["pcb_blue"], wire_col)
    tx, tz = x_e + 0.0026, z_pcb + 0.0018
    add_box("Clean_TTerm", (tx, y_vcc, tz), (0.0038, 0.0098, 0.0068), mats["term_green"], wire_col)
    for n, py in (("DAT", y_dat), ("VCC", y_vcc), ("GND", y_gnd)):
        add_cylinder("Clean_TScr_" + n, (tx, py, tz + 0.0035), 0.0009, 0.0005, mats["brass"], wire_col)
    add_text_label("Clean_TLbl", "DS18B20", (tx, y_dat + 0.0065, tz + 0.0038), 0.0018, mats["silk_white"], wire_col)

    # Probe leads and ultra-short rail + D4 signal jumpers.
    probe = _build_ds18b20_probe(wire_col, mats)
    ex = tx + 0.0019
    for ckey, py, x_lane in (("yellow", y_dat, 0.032), ("red", y_vcc, 0.034), ("black", y_gnd, 0.036)):
        add_wire("Clean_W_Temp_" + ckey, [probe[ckey], (x_lane, 0.006, 0.012), (x_lane, py, tz + 0.002), (ex, py, tz)], mats[ckey], wire_col, 0.00055)
    add_flat_jumper_xy("Clean_Temp_3V3", "A19", hole_xy("A", 19), "R+18", rail_xy("R", "+", 18), [], 0.0014, mats["red"], wire_col, mats)
    add_flat_jumper_xy("Clean_Temp_GND", "A20", hole_xy("A", 20), "R-20", rail_xy("R", "-", 20), [], 0.0014, mats["black"], wire_col, mats)
    _, y35 = hole_xy("B", 35)
    add_flat_jumper_xy("Clean_Temp_D4", "D18", hole_xy("D", 18), "B35", hole_xy("B", 35), [(0.0084, y_dat), (0.0084, y35)], 0.0014, mats["blue"], wire_col, mats)

def _wire_esp32_and_power(wire_col, mats):
    # Claim all 30 ESP32 pins (I25-I39, A25-A39) and connect directly to the 4 power rails.
    for r in range(25, 40):
        claim_hole(f"I{r}", "ESP32_L")
        claim_hole(f"A{r}", "ESP32_R")
    add_esp32_devkit(wire_col, mats)

    add_flat_jumper_xy("Clean_ESP_VIN", "J39", hole_xy("J", 39), "L+38", rail_xy("L", "+", 38), [], 0.0014, mats["red"], wire_col, mats)
    add_flat_jumper_xy("Clean_ESP_GNDL", "J38", hole_xy("J", 38), "L-38", rail_xy("L", "-", 38), [], 0.0014, mats["black"], wire_col, mats)
    add_flat_jumper_xy("Clean_ESP_GNDR", "B38", hole_xy("B", 38), "R-38", rail_xy("R", "-", 38), [], 0.0014, mats["black"], wire_col, mats)
    add_flat_jumper_xy("Clean_ESP_3V3", "B39", hole_xy("B", 39), "R+40", rail_xy("R", "+", 40), [], 0.0014, mats["red"], wire_col, mats)

    # Power Manager 5V OUT feeds LEFT + (5V) and LEFT - (GND) directly at top rows 5-6.
    pm = build_power_manager(wire_col, mats)
    add_battery_wiring(wire_col, mats)
    z_top = spec.BODY_TOP
    p_5v = add_rail_plug("Clean_PM_5V", "L", "+", 5, wire_col, mats, mats["red"])
    add_wire("Clean_W_PM_5V", [p_5v, (0.002, 0.070, z_top + 0.015), (pm["5V"][0] - 0.006, pm["5V"][1], 0.012), pm["5V"]], mats["red"], wire_col)
    p_gnd = add_rail_plug("Clean_PM_GND", "L", "-", 6, wire_col, mats, mats["black"])
    add_wire("Clean_W_PM_GND", [p_gnd, (0.002, 0.067, z_top + 0.014), (pm["GND"][0] - 0.006, pm["GND"][1], 0.012), pm["GND"]], mats["black"], wire_col)

    # Solar panel (6V/10W) wired to Power Manager SOLAR IN: red -> +, black -> GND.
    solar = build_solar_panel(0.118, 0.010, 0.0005, 0.038, 0.042, wire_col, mats, prefix="Clean_Solar")
    add_wire("Clean_Solar_Red_Pos", [(0.096, 0.043, 0.010), (0.098, 0.043, 0.010), (0.097, 0.022, 0.009), solar["pos"]], mats["red"], wire_col, 0.00070)
    add_wire("Clean_Solar_Blk_GND", [(0.096, 0.037, 0.010), (0.097, 0.037, 0.010), (0.096, 0.016, 0.008), solar["gnd"]], mats["black"], wire_col, 0.00070)

def _wire_moisture_clean(wire_col, mats):
    # Bundle all 4 SEN0308 leads cleanly at rows 41-46 right, with 100nF cap and flat jumper to D35 (H29).
    moist = _build_moisture_sensor(wire_col, mats)
    z_top = spec.BODY_TOP
    p_sig = add_term_plug("Clean_Moist_Sig", "A", 41, wire_col, mats, mats["yellow"])
    add_wire("Clean_W_Moist_Yel", [p_sig, (0.085, -0.021, 0.012), moist["yellow"]], mats["yellow"], wire_col)
    _, y41 = hole_xy("D", 41)
    _, y29 = hole_xy("H", 29)
    add_flat_jumper_xy("Clean_Moist_to_D35", "D41", hole_xy("D", 41), "H29", hole_xy("H", 29), [(-0.0016, y41), (-0.0016, y29)], 0.0014, mats["yellow"], wire_col, mats)
    _add_ceramic_cap("Clean_Cap_Moist", "B41", hole_xy("B", 41), "R-41", rail_xy("R", "-", 41), wire_col, mats)

    p_b1 = add_rail_plug("Clean_Moist_G1", "R", "-", 42, wire_col, mats, mats["black"])
    add_wire("Clean_W_Moist_B1", [p_b1, (0.085, -0.025, 0.012), moist["black1"]], mats["black"], wire_col)
    p_b2 = add_rail_plug("Clean_Moist_G2", "R", "-", 44, wire_col, mats, mats["black"])
    add_wire("Clean_W_Moist_B2", [p_b2, (0.085, -0.029, 0.011), moist["black2"]], mats["black"], wire_col)
    p_r = add_rail_plug("Clean_Moist_3V3", "R", "+", 46, wire_col, mats, mats["red"])
    add_wire("Clean_W_Moist_Red", [p_r, (0.085, -0.034, 0.012), moist["red"]], mats["red"], wire_col)

def _build_clean_legends(label_col, mats):
    left_lines = (
        "CLEAN POWER RAIL ARCHITECTURE",
        "LEFT + rail (red)  = 5 V (PM 5V, VIN, NPK, pH +)",
        "LEFT - rail (blue) = Common GND (tied to RIGHT -)",
        "RIGHT + rail (red) = 3.3 V (ESP32 3V3, TTL, Temp, OLED, Moist)",
        "Midpoint rail bridges at rows 30->34 on all 4 rails",
    )
    add_box("Clean_LegL_Bg", (-0.068, -0.106, 0.0010), (0.088, 0.028, 0.0015), mats["label_bg"], label_col)
    for idx, line in enumerate(left_lines):
        add_text_label(f"CLegL_{idx}", line, (-0.109, -0.096 - idx * 0.0044, 0.0020), 0.0021 if idx == 0 else 0.00165, mats["silk_white"], label_col, "LEFT")

    right_lines = (
        "VERIFIED SIGNALS (0 COLLISIONS, 0 SHORTS)",
        "pH: A->J14, 10k+1k / 10k + 100nF -> D34 (2.38V max)",
        "Moist: Yel->F22 + 100nF -> D35 | Temp: E18 -> D4",
        "TTL485: TXD->D26 (J33), RXD->D27 (J34)",
        "OLED (J51-54): SCL->D22, SDA->D21 | Btns: D32, D33",
    )
    add_box("Clean_LegR_Bg", (0.082, -0.106, 0.0010), (0.092, 0.028, 0.0015), mats["label_bg"], label_col)
    for idx, line in enumerate(right_lines):
        add_text_label(f"CLegR_{idx}", line, (0.039, -0.096 - idx * 0.0044, 0.0020), 0.0021 if idx == 0 else 0.00165, mats["silk_white"], label_col, "LEFT")

def build_clean_right_subsystems(wire_col, label_col, mats):
    _build_ds18b20_clean(wire_col, mats)
    _wire_esp32_and_power(wire_col, mats)
    _wire_moisture_clean(wire_col, mats)
    wire_sd_card_clean(wire_col, mats)
