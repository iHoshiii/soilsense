# 30-pin ESP32-WROOM-32 DevKit plugged into I25-I39 (left) and A25-A39 (right).
import bpy
from . import spec
from .wire_utils import add_box, add_text_label, hole_xy

LEFT_PINS = (
    "EN", "VP", "VN", "D34", "D35", "D32", "D33", "D25",
    "D26", "D27", "D14", "D12", "D13", "GND", "VIN",
)
RIGHT_PINS = (
    "D23", "D22", "TX0", "RX0", "D21", "D19", "D18", "D5",
    "TX2", "RX2", "D4", "D2", "D15", "GND", "3V3",
)

def add_esp32_devkit(wire_col, mats):
    # Create a toggleable ESP32_DevKit sub-collection so under-board jumpers stay inspectable.
    esp_col = bpy.data.collections.new("ESP32_DevKit")
    wire_col.children.link(esp_col)

    x_l, y_top = hole_xy("I", 25)
    x_r, y_bot = hole_xy("A", 39)
    cx = (x_l + x_r) * 0.5
    cy = (y_top + y_bot) * 0.5
    z_bb = spec.BODY_TOP

    # PCB spans rows 25..39 plus antenna overhang at top and USB overhang at bottom (~51.5 x 28.0 mm).
    pcb_w = (x_r - x_l) + 0.0028
    pcb_h = (y_top - y_bot) + 0.0155
    pcb_t = 0.0016
    pcb_cy = cy + 0.0028
    z_pcb = z_bb + 0.0086
    z_pcb_top = z_pcb + pcb_t * 0.5

    # Two 15-pin male headers bridging breadboard holes I25-I39 and A25-A39 up to the ESP32 PCB.
    hdr_h = (y_top - y_bot) + 0.0024
    add_box("ESP32_Hdr_Left", (x_l, cy, z_pcb - 0.0020), (0.0024, hdr_h, 0.0025), mats["dupont"], esp_col)
    add_box("ESP32_Hdr_Right", (x_r, cy, z_pcb - 0.0020), (0.0024, hdr_h, 0.0025), mats["dupont"], esp_col)

    for idx in range(15):
        row = 25 + idx
        _, py = hole_xy("I", row)
        add_box(f"ESP32_PinL_{row}", (x_l, py, z_bb + 0.0036), (0.0006, 0.0006, 0.0110), mats["metal"], esp_col)
        add_box(f"ESP32_PinR_{row}", (x_r, py, z_bb + 0.0036), (0.0006, 0.0006, 0.0110), mats["metal"], esp_col)
        add_box(f"ESP32_PadL_{row}", (x_l, py, z_pcb_top + 0.0001), (0.0014, 0.0014, 0.0002), mats["gold"], esp_col)
        add_box(f"ESP32_PadR_{row}", (x_r, py, z_pcb_top + 0.0001), (0.0014, 0.0014, 0.0002), mats["gold"], esp_col)
        add_text_label(f"ESP_L_{LEFT_PINS[idx]}", LEFT_PINS[idx], (x_l + 0.0018, py, z_pcb_top + 0.0003), 0.00155, mats["silk_white"], esp_col, "LEFT")
        add_text_label(f"ESP_R_{RIGHT_PINS[idx]}", RIGHT_PINS[idx], (x_r - 0.0018, py, z_pcb_top + 0.0003), 0.00155, mats["silk_white"], esp_col, "RIGHT")

    # Main matte-black ESP32 DevKit PCB.
    add_box("ESP32_PCB", (cx, pcb_cy, z_pcb), (pcb_w, pcb_h, pcb_t), mats["probe_body"], esp_col)

    # ESP-WROOM-32 silver RF metal shield can and PCB antenna keep-out area at the top (row 25 end).
    can_y = y_top - 0.0040
    add_box("ESP32_Antenna_Zone", (cx, y_top + 0.0072, z_pcb_top + 0.0001), (0.0175, 0.0062, 0.0002), mats["ic_black"], esp_col)
    add_box("ESP32_RF_Shield", (cx, can_y, z_pcb_top + 0.0016), (0.0165, 0.0155, 0.0032), mats["metal"], esp_col)
    add_text_label("ESP32_Can_Lbl1", "ESP-WROOM-32", (cx, can_y + 0.0018, z_pcb_top + 0.0034), 0.0016, mats["ic_black"], esp_col)
    add_text_label("ESP32_Can_Lbl2", "WiFi + BT", (cx, can_y - 0.0022, z_pcb_top + 0.0034), 0.0013, mats["ic_black"], esp_col)

    # CP2102 UART bridge, 3.3V regulator, EN/BOOT buttons, and Micro-USB port at bottom (row 39 end).
    add_box("ESP32_CP2102", (cx, y_bot + 0.0095, z_pcb_top + 0.0007), (0.0052, 0.0052, 0.0014), mats["ic_black"], esp_col)
    add_box("ESP32_AMS1117", (cx - 0.0052, y_bot + 0.0045, z_pcb_top + 0.0009), (0.0045, 0.0062, 0.0018), mats["ic_black"], esp_col)
    add_box("ESP32_Btn_EN", (cx - 0.0062, y_bot - 0.0010, z_pcb_top + 0.0010), (0.0034, 0.0042, 0.0020), mats["metal"], esp_col)
    add_box("ESP32_Btn_BOOT", (cx + 0.0062, y_bot - 0.0010, z_pcb_top + 0.0010), (0.0034, 0.0042, 0.0020), mats["metal"], esp_col)
    add_box("ESP32_MicroUSB", (cx, y_bot - 0.0035, z_pcb_top + 0.0016), (0.0076, 0.0058, 0.0030), mats["metal"], esp_col)
    add_text_label("ESP32_USB_Lbl", "USB", (cx, y_bot - 0.0035, z_pcb_top + 0.0033), 0.0014, mats["ic_black"], esp_col)
    return esp_col
