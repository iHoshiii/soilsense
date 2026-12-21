# Physical dimensions and tie-point layout for the 840-pin breadboard (meters).
PITCH = 0.00254
COLS = 63
LENGTH = 0.1715
WIDTH = 0.0550
HEIGHT = 0.0095
PAD_HEIGHT = 0.0010
LINER_HEIGHT = 0.0002
BODY_BOTTOM = PAD_HEIGHT
BODY_TOP = HEIGHT

HOLE_CHAMFER = 0.00150
HOLE_INNER = 0.00105
CHAMFER_DROP = 0.00025
HOLE_DEPTH = 0.0028

TROUGH_OUTER = 0.00165
TROUGH_INNER = 0.00105
TROUGH_DEPTH = 0.00145

SEAM_Y = 0.01830
SEAM_HALF = 0.00022
SEAM_DEPTH = 0.00045

RAIL_INNER_Y = 0.02108
RAIL_OUTER_Y = 0.02362
RAIL_Y = (-RAIL_OUTER_Y, -RAIL_INNER_Y, RAIL_INNER_Y, RAIL_OUTER_Y)

TOP_ROWS = ("A", "B", "C", "D", "E")
BOT_ROWS = ("F", "G", "H", "I", "J")

TERMINAL_Y = {
    "A": 5.5 * PITCH,
    "B": 4.5 * PITCH,
    "C": 3.5 * PITCH,
    "D": 2.5 * PITCH,
    "E": 1.5 * PITCH,
    "F": -1.5 * PITCH,
    "G": -2.5 * PITCH,
    "H": -3.5 * PITCH,
    "I": -4.5 * PITCH,
    "J": -5.5 * PITCH,
}

# Five groups of five holes on each side of the center rail split.
RAIL_LEFT_GROUPS = ((1, 5), (7, 11), (13, 17), (19, 23), (25, 29))
RAIL_RIGHT_GROUPS = ((33, 37), (39, 43), (45, 49), (51, 55), (57, 61))
RAIL_GROUPS = RAIL_LEFT_GROUPS + RAIL_RIGHT_GROUPS

DOVETAIL_X = (-0.065, 0.0, 0.065)

def col_x(col_idx):
    # Return X coordinate centered around 0 for 0-based column index 0..63.
    return (col_idx - (COLS - 1) * 0.5) * PITCH

def rail_col_indices():
    # Return sorted list of all 50 active column indices along each power rail.
    cols = []
    for start, end in RAIL_GROUPS:
        cols.extend(range(start, end + 1))
    return cols

def all_hole_coords():
    # Return (terminal_coords, rail_coords) as lists of (x, y) tuples.
    term = [(col_x(c), TERMINAL_Y[r]) for r in TOP_ROWS + BOT_ROWS for c in range(COLS)]
    rcols = rail_col_indices()
    rails = [(col_x(c), y) for y in RAIL_Y for c in rcols]
    return term, rails
