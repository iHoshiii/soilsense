# Power-rail coordinate lookup, pin-collision tracker, and rail-to-hole jumper builders.
from mathutils import Vector
from breadboard_840 import spec
from breadboard_840.jumper_mesh import _add_poly_wire
from breadboard_840.wire_utils import add_box, add_text_label, hole_xy

VALID_RAIL_ROWS = {spec.COLS - c for c in spec.rail_col_indices()}
USED_HOLES = {}

def reset_tracker():
    USED_HOLES.clear()

def claim_hole(key, owner):
    # Enforce single occupancy on every breadboard and power-rail hole.
    if key in USED_HOLES:
        raise ValueError(f"Duplicate hole {key}: {USED_HOLES[key]} vs {owner}")
    USED_HOLES[key] = owner

def rail_xy(side, pol, row_num):
    # Return world (x, y) for a power-rail hole ('L'/'R', '+'/'-', 1-based row_num).
    assert row_num in VALID_RAIL_ROWS, f"No rail hole at row {row_num}"
    if side == "L":
        x = -spec.RAIL_OUTER_Y if pol == "+" else -spec.RAIL_INNER_Y
    else:
        x = spec.RAIL_INNER_Y if pol == "+" else spec.RAIL_OUTER_Y
    y = spec.col_x(spec.COLS - row_num)
    return (x, y)

def add_rail_plug(name, side, pol, row_num, col, mats, sleeve_mat=None):
    # Place a male DuPont plug into a verified power-rail hole and return wire exit point.
    claim_hole(f"{side}{pol}{row_num}", name)
    x, y = rail_xy(side, pol, row_num)
    z_top = spec.BODY_TOP
    add_box(name + "_Pin", (x, y, z_top - 0.0008), (0.0006, 0.0006, 0.0032), mats["metal"], col)
    add_box(name + "_Boot", (x, y, z_top + 0.0046), (0.0021, 0.0021, 0.0072), mats["dupont"], col)
    if sleeve_mat is not None:
        add_box(name + "_Band", (x, y, z_top + 0.0074), (0.00225, 0.00225, 0.0018), sleeve_mat, col)
    return (x, y, z_top + 0.0082)

def add_flat_jumper_xy(name, key_a, xy_a, key_b, xy_b, mid_xy, z_clear, mat, col, mats):
    # Build a flat U-shaped solid-core jumper between any two breadboard or rail holes.
    claim_hole(key_a, name)
    claim_hole(key_b, name)
    x0, y0 = xy_a
    x1, y1 = xy_b
    z_top = spec.BODY_TOP
    z_run = z_top + z_clear
    z_in = z_top - 0.0022
    pts = [(x0, y0, z_in), (x0, y0, z_run)] + [(x, y, z_run) for x, y in mid_xy] + [(x1, y1, z_run), (x1, y1, z_in)]
    _add_poly_wire(name + "_Core", pts, mats["metal"], col, 0.00032)
    flat = [(x0, y0, z_run)] + [(x, y, z_run) for x, y in mid_xy] + [(x1, y1, z_run)]
    p0, p1 = Vector(flat[0]), Vector(flat[1])
    pe, pp = Vector(flat[-1]), Vector(flat[-2])
    d0 = min(0.0008, (p1 - p0).length * 0.35)
    d1 = min(0.0008, (pp - pe).length * 0.35)
    ins = [tuple(p0 + (p1 - p0).normalized() * d0)] + flat[1:-1] + [tuple(pe + (pp - pe).normalized() * d1)]
    return _add_poly_wire(name, ins, mat, col, 0.00056)

def add_term_plug(name, letter, row_num, col, mats, sleeve_mat=None):
    # Tracked wrapper around breadboard terminal DuPont plug placement.
    claim_hole(f"{letter.upper()}{row_num}", name)
    x, y = hole_xy(letter, row_num)
    z_top = spec.BODY_TOP
    add_box(name + "_Pin", (x, y, z_top - 0.0008), (0.0006, 0.0006, 0.0032), mats["metal"], col)
    add_box(name + "_Boot", (x, y, z_top + 0.0046), (0.0021, 0.0021, 0.0072), mats["dupont"], col)
    if sleeve_mat is not None:
        add_box(name + "_Band", (x, y, z_top + 0.0074), (0.00225, 0.00225, 0.0018), sleeve_mat, col)
    return (x, y, z_top + 0.0082)

def build_rail_bridges_and_badges(wire_col, label_col, mats):
    # Bridge all four midpoint rail splits (row 30 to 34), tie both GND rails, and label rails.
    for side, pol, ckey in (("L", "+", "red"), ("L", "-", "black"), ("R", "+", "red"), ("R", "-", "black")):
        add_flat_jumper_xy(
            f"RailBridge_{side}_{pol}",
            f"{side}{pol}30", rail_xy(side, pol, 30),
            f"{side}{pol}34", rail_xy(side, pol, 34),
            [], 0.0014, mats[ckey], wire_col, mats,
        )
    # Tie LEFT GND (-) rail to RIGHT GND (-) rail cleanly at bottom row 62.
    add_flat_jumper_xy(
        "RailBridge_GND_Bottom",
        "L-62", rail_xy("L", "-", 62),
        "R-62", rail_xy("R", "-", 62),
        [], 0.0014, mats["black"], wire_col, mats,
    )
    z_lbl = spec.BODY_TOP + 0.0012
    for tag, x, cmat in (("5V", -0.024, mats["red"]), ("GND", -0.019, mats["silk_white"]), ("3.3V", 0.020, mats["red"]), ("GND", 0.025, mats["silk_white"])):
        add_box(f"RailBadgeBg_{tag}_{x:.3f}", (x, 0.0905, z_lbl - 0.0004), (0.0052, 0.0042, 0.0008), mats["label_bg"], label_col)
        add_text_label(f"RailBadge_{tag}_{x:.3f}", tag, (x, 0.0905, z_lbl + 0.0002), 0.0017, cmat, label_col)
