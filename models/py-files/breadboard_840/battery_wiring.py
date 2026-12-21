# 3-slot parallel 18650 battery pack, white 4-pin locking plug, and 4-wire harness (2 red, 2 black).
import math
from .wire_utils import (
    add_box,
    add_cylinder,
    add_text_label,
    add_wire,
)

def _build_locking_connector(cx, cy, cz, col, mats):
    # Build the mated white 4-pin nylon locking connector matching the reference photo.
    add_box("Bat_Plug_Left", (cx - 0.0046, cy, cz), (0.0092, 0.0112, 0.0048), mats["conn_white"], col)
    add_box("Bat_Plug_Collar", (cx + 0.0002, cy, cz), (0.0022, 0.0128, 0.0056), mats["conn_white"], col)
    add_box("Bat_Plug_Right", (cx + 0.0052, cy, cz), (0.0086, 0.0102, 0.0044), mats["conn_white"], col)
    # Side locking latch tab on the top face of the nylon housing.
    add_box("Bat_Plug_Latch", (cx + 0.0018, cy, cz + 0.0031), (0.0068, 0.0036, 0.0014), mats["conn_white"], col)
    add_text_label("Bat_Plug_Lbl", "4-PIN PLUG", (cx, cy - 0.0092, cz + 0.0025), 0.0018, mats["silk_white"], col)
    return (cx - 0.0092, cx + 0.0095)

def _build_battery_holder(cx, cy, col, mats):
    # Build a 3-slot parallel 18650 Li-ion battery holder with three cylindrical cells.
    hw, hh, ht = 0.056, 0.074, 0.016
    add_box("Bat_Holder_Base", (cx, cy, 0.0022), (hw, hh, 0.0044), mats["probe_body"], col)
    add_box("Bat_Holder_TopWall", (cx, cy + hh * 0.5 - 0.0022, ht * 0.5), (hw, 0.0044, ht), mats["probe_body"], col)
    add_box("Bat_Holder_BotWall", (cx, cy - hh * 0.5 + 0.0022, ht * 0.5), (hw, 0.0044, ht), mats["probe_body"], col)
    for dx in (-hw * 0.5 + 0.0016, -0.0090, 0.0090, hw * 0.5 - 0.0016):
        add_box(f"Bat_Rib_{dx:.3f}", (cx + dx, cy, ht * 0.45), (0.0020, hh - 0.008, ht * 0.72), mats["probe_body"], col)

    # Two red 18650 cells installed in slots 1-2; slot 3 left empty with visible metal contacts.
    cell_z = 0.0105
    for idx, dx in enumerate((-0.018, 0.0)):
        cell_x = cx + dx
        add_cylinder(f"Cell_18650_{idx + 1}", (cell_x, cy, cell_z), 0.0076, 0.062, mats["cell_red"], col, (math.pi * 0.5, 0.0, 0.0))
        add_cylinder(f"Cell_CapPos_{idx + 1}", (cell_x, cy + 0.0318, cell_z), 0.0038, 0.0018, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
        add_cylinder(f"Cell_CapNeg_{idx + 1}", (cell_x, cy - 0.0315, cell_z), 0.0068, 0.0012, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
        add_text_label(f"Cell_PosLbl_{idx + 1}", "+", (cell_x, cy + 0.0255, cell_z + 0.0078), 0.0030, mats["silk_white"], col)
        add_text_label(f"Cell_NegLbl_{idx + 1}", "-", (cell_x, cy - 0.0255, cell_z + 0.0078), 0.0034, mats["silk_white"], col)
    empty_x = cx + 0.018
    add_box("Bat_Empty_PosTab", (empty_x, cy + 0.0320, cell_z), (0.006, 0.0012, 0.008), mats["metal"], col)
    add_cylinder("Bat_Empty_NegSpring", (empty_x, cy - 0.0295, cell_z), 0.0034, 0.0055, mats["metal"], col, (math.pi * 0.5, 0.0, 0.0))
    add_text_label("Bat_Empty_Lbl", "EMPTY", (empty_x, cy, 0.0046), 0.0020, mats["silk_white"], col)

    add_text_label("Bat_Title", "3-SLOT PARALLEL HOLDER", (cx, cy + hh * 0.5 + 0.0055, ht + 0.001), 0.0024, mats["silk_white"], col)
    add_text_label("Bat_Sub", "2x Red 18650 (3.7 V)", (cx, cy - hh * 0.5 - 0.0045, ht + 0.001), 0.0020, mats["silk_white"], col)
    return cx - hw * 0.5

def add_battery_wiring(wire_col, mats):
    # Add Power Manager white 4-pin BAT socket, locking inline plug, 3x18650 pack, and 4 parallel leads.
    pm_right_x = 0.096
    bat_y = 0.056
    z_sock = 0.0074

    # White 4-pin PH2.0 battery socket mounted on the right edge of the Waveshare Power Manager.
    add_box("PM_Bat_Socket", (pm_right_x - 0.0028, bat_y, z_sock), (0.0062, 0.0112, 0.0048), mats["conn_white"], wire_col)
    add_text_label("PM_Lbl_BAT", "BAT", (pm_right_x - 0.0095, bat_y, z_sock + 0.0010), 0.0019, mats["silk_white"], wire_col, "RIGHT")

    plug_l, plug_r = _build_locking_connector(0.114, bat_y, z_sock, wire_col, mats)
    holder_left_x = _build_battery_holder(0.160, bat_y, wire_col, mats)

    # Four parallel battery leads: 2 red (top +) and 2 black (bottom -).
    leads = (
        ("Bat_Red_1", 0.0033, "red"),
        ("Bat_Red_2", 0.0011, "red"),
        ("Bat_Black_1", -0.0011, "black"),
        ("Bat_Black_2", -0.0033, "black"),
    )
    for name, dy, color_key in leads:
        y = bat_y + dy
        add_wire(name + "_PM_Side", [
            (pm_right_x + 0.0003, y, z_sock),
            (pm_right_x + 0.0045, y, z_sock + 0.0008),
            (plug_l, y, z_sock),
        ], mats[color_key], wire_col, radius=0.00060)
        add_wire(name + "_Pack_Side", [
            (plug_r, y, z_sock),
            ((plug_r + holder_left_x) * 0.5, y, z_sock + 0.0012),
            (holder_left_x + 0.001, y, z_sock),
        ], mats[color_key], wire_col, radius=0.00060)
