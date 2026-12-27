# Hinged OLED protective sun-shield door, printable hinge pin, and 4 detachable solar corner locks.
import math
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh
from .lid_mesh import _cyl_y_mesh, _solar_rail_specs

def create_oled_door(col, mat):
    # Top-hinged flip-up sun-shield visor extending in -X over the landscape OLED window.
    hx, (ox, oy), hz, z_lid = spec.OLED_HINGE_X, spec.OLED_WIN_XY, spec.OLED_HINGE_Z, spec.TOTAL_H
    door_w = (hx - 0.0022) - (ox - spec.OLED_WIN_WH[0] * 0.5 - 0.0038)
    door_h = spec.OLED_WIN_WH[1] + 0.0046
    leaf_x = -0.0022 - door_w * 0.5
    leaf_z = (z_lid + 0.0011) - hz

    door = _box_mesh("Enclosure_OLED_Door", (leaf_x, 0.0, leaf_z), (door_w, door_h, 0.0020))
    col.objects.link(door)

    # Center interlocking hinge knuckle (0.5 mm side gap, 4.60 mm bore clears 4.00 mm threaded tip by 0.30 mm/side).
    _apply_bool(door, _cyl_y_mesh("_DoorKnuckle", (0.0, 0.0, 0.0), 0.00345, 0.0102), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorArm", (-0.0024, 0.0, leaf_z + 0.0006), (0.0056, 0.0098, 0.0032)), "UNION", col)
    _apply_bool(door, _cyl_y_mesh("_DoorBore", (0.0, 0.0, 0.0), 0.00230, 0.015), "DIFFERENCE", col)

    lx = -0.0022 - door_w
    _apply_bool(door, _box_mesh("_DoorTab", (lx - 0.0016, 0.0, leaf_z + 0.0008), (0.0042, 0.0095, 0.0026)), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorSnapNub", (ox - spec.OLED_WIN_WH[0] * 0.5 - 0.0024 - hx, 0.0, leaf_z - 0.0012), (0.0011, 0.0062, 0.0010)), "UNION", col)

    door.location = (hx, oy, hz)
    door.data.materials.clear()
    door.data.materials.append(mat)
    return door

def create_solar_corner_locks(col, mat):
    # Four bolted C-channel rails (12 mm gap) with underside M5.5 threads + anti-spin pegs + 2 side panel clamps.
    from .screws_mesh import cut_threaded_hole_axis
    z_lid = spec.TOTAL_H
    elev, slot_h, lip_t, wall_t, shelf_w, lip_w = spec.SOLAR_ELEV, spec.SOLAR_THICK + 0.0010, 0.0030, 0.0045, 0.0121, 0.0055
    rail_len, total_h, dy = spec.SOLAR_RAIL_LEN, elev + slot_h + lip_t, spec.SOLAR_RAIL_PEG_DY
    z_clamp = z_lid + elev + 0.0017
    clamp_y = {"TR": 0.0540, "BR": -0.0540}
    rails = []
    for tag, ix, wx, px, cy in _solar_rail_specs():
        rail = _box_mesh(f"Solar_Rail_{tag}", (wx, cy, z_lid + total_h * 0.5), (wall_t, rail_len, total_h))
        col.objects.link(rail)
        inner_x = wx + ix * (wall_t * 0.5)
        shelf_cx = inner_x + ix * (shelf_w * 0.5 - 0.0004)
        _apply_bool(rail, _box_mesh(f"_RailShelf_{tag}", (shelf_cx, cy, z_lid + elev * 0.5), (shelf_w + 0.0008, rail_len, elev)), "UNION", col)
        lip_cx = inner_x + ix * (lip_w * 0.5 - 0.0004)
        _apply_bool(rail, _box_mesh(f"_RailLip_{tag}", (lip_cx, cy, z_lid + elev + slot_h + lip_t * 0.5), (lip_w + 0.0008, rail_len, lip_t)), "UNION", col)
        _apply_bool(rail, _box_mesh(f"_RailPeg_{tag}", (px, cy + dy, z_lid - 0.0012), (0.0038, 0.0038, 0.0032)), "UNION", col)
        cut_threaded_hole_axis(rail, col, f"_RailThr_{tag}", (px, cy - dy, z_lid - 0.0017), (px, cy - dy, z_lid + 0.0098))
        if tag in clamp_y:
            cly = clamp_y[tag]
            boss_cx = wx - ix * (wall_t * 0.5 + 0.0020)
            _apply_bool(rail, _box_mesh(f"_ClampBoss_{tag}", (boss_cx, cly, z_clamp), (0.0048, 0.0108, 0.0108)), "UNION", col)
            x_out = wx - ix * (wall_t * 0.5 + 0.0055)
            x_in = inner_x + ix * 0.0015
            cut_threaded_hole_axis(rail, col, f"_ClampThr_{tag}", (x_out, cly, z_clamp), (x_in, cly, z_clamp))
        rail.data.materials.clear()
        rail.data.materials.append(mat)
        rails.append(rail)
    return rails

def add_lid_labels(col, lid, door, accent_mat, light_mat):
    # Embossed landscape labels oriented for holding the front control strip horizontally.
    z_top = spec.TOTAL_H + 0.0002
    rot_h = -math.pi * 0.5
    specs = (
        ("Title", "SOILSENSE", (-0.052, -0.036, z_top), 0.0046, lid, accent_mat, rot_h),
        ("Scan", "SCAN", (spec.SCAN_BTN_XY[0] - 0.0125, spec.SCAN_BTN_XY[1], z_top), 0.0028, lid, accent_mat, rot_h),
        ("View", "VIEW", (spec.VIEW_BTN_XY[0] - 0.0125, spec.VIEW_BTN_XY[1], z_top), 0.0028, lid, accent_mat, rot_h),
        ("Pwr", "PWR", (spec.PWR_SW_XY[0] - 0.0125, spec.PWR_SW_XY[1], z_top), 0.0028, lid, accent_mat, rot_h),
        ("Temp", "TEMP", (-0.062, -0.091, z_top), 0.0024, lid, accent_mat, 0.0),
        ("Moist", "MOIST", (-0.038, -0.091, z_top), 0.0024, lid, accent_mat, 0.0),
        ("PH", "pH BNC", (0.030, -0.091, z_top), 0.0024, lid, accent_mat, 0.0),
        ("NPK", "NPK", (0.063, -0.091, z_top), 0.0024, lid, accent_mat, 0.0),
        ("Door", "SCREEN COVER", (-0.015, 0.0, -0.0014), 0.0023, door, light_mat, rot_h),
    )
    for tag, text, loc, size, parent, lmat, rz in specs:
        fc = bpy.data.curves.new("Lbl_" + tag, type="FONT")
        fc.body, fc.size, fc.extrude = text, size, 0.00025
        fc.align_x, fc.align_y = "CENTER", "CENTER"
        obj = bpy.data.objects.new("LidLbl_" + tag, fc)
        obj.location = loc
        obj.rotation_euler = (0.0, 0.0, rz)
        obj.data.materials.append(lmat)
        col.objects.link(obj)
        obj.parent = parent

def create_hinge_pin(col, mat, name="OLED_Hinge_Pin"):
    # Locking M4.2x1.4 hinge screw: Phillips pan head (top) + smooth 3.6 mm pivot + threaded tip (locks bottom knuckle).
    from .screws_mesh import _mesh_from_rings, _phillips_cutter, _thread_profile
    segs, head_r, head_h, smooth_l, thr_l = 24, 0.0033, 0.0028, 0.0148, 0.0056
    r_piv, r_min, r_maj, pitch = 0.00180, 0.00145, 0.00200, 0.0014
    total_s = smooth_l + thr_l
    rings = max(14, int(round(thr_l / 0.00022)))
    coords = []
    for iz in range(rings + 1):
        z = -total_s + thr_l * (iz / rings)
        taper = min(1.0, max(0.0, (z + total_s) / 0.0008), max(0.0, (-smooth_l - z) / 0.0008))
        row = []
        for it in range(segs):
            th = 0.137 + 2.0 * math.pi * (it / segs)
            phase = ((z / pitch) - (th / (2.0 * math.pi))) % 1.0
            r = r_min + (r_maj - r_min) * _thread_profile(phase) * taper
            row.append((r * math.cos(th), r * math.sin(th), z))
        coords.append(row)
    for z_v, r_v in ((-smooth_l + 0.00015, r_piv), (0.0, r_piv), (0.00015, head_r), (head_h * 0.72, head_r), (head_h, head_r * 0.88)):
        coords.append([(r_v * math.cos(0.137 + 2.0 * math.pi * (it / segs)), r_v * math.sin(0.137 + 2.0 * math.pi * (it / segs)), z_v) for it in range(segs)])
    pin = _mesh_from_rings(name, 0.0, 0.0, -total_s, head_h, coords)
    col.objects.link(pin)
    _apply_bool(pin, _phillips_cutter("_PH1_" + name, head_h, r_top=0.0022, depth=0.0019), "DIFFERENCE", col)
    pin.rotation_euler = (-math.pi * 0.5, 0.0, 0.0)
    pin.location = (spec.OLED_HINGE_X, spec.OLED_WIN_XY[1] + 0.0100, spec.OLED_HINGE_Z)
    pin.data.materials.clear()
    pin.data.materials.append(mat)
    return pin

def create_oled_back_clamp(col, mat):
    # Bolt-on horizontal underside clamp bridge (4.5 mm gap + edge ribs clear back SMDs and all 4 header pins).
    px, py = spec.OLED_PCB_XY
    cx = px - 0.0020
    z_boss_bot = spec.BASE_H - 0.0066
    bar_t = 0.0026
    clamp = _box_mesh("OLED_Back_Clamp", (cx, py, z_boss_bot - bar_t * 0.5), (0.0200, 0.0530, bar_t))
    col.objects.link(clamp)
    # Two narrow 3.2 mm edge pressure ribs (2.1 mm tall -> 4.5 mm safe OLED cavity, center SMD zone open).
    for tag, dy in (("R", -0.0115), ("L", 0.0115)):
        _apply_bool(clamp, _box_mesh("_OLEDClampRib_" + tag, (cx, py + dy, z_boss_bot + 0.00105), (0.0180, 0.0032, 0.0023)), "UNION", col)
    for tag, by in (("R", py - 0.0215), ("L", py + 0.0215)):
        _apply_bool(clamp, _cyl_mesh("_OLEDClampHole_" + tag, (cx, by, z_boss_bot - bar_t * 0.5), spec.LID_HOLE_R, 0.0080, 28), "DIFFERENCE", col)
    clamp.data.materials.clear()
    clamp.data.materials.append(mat)
    return clamp
