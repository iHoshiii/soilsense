# Hinged OLED protective sun-shield door and 4 detachable solar panel corner locks.
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh
from .lid_mesh import _cyl_y_mesh, _solar_lock_socket_coords

def create_oled_door(col, mat):
    # Build hinged sun-shield door with its object pivot directly on the hinge pin axis for swinging.
    hx = spec.OLED_HINGE_X
    ox, oy = spec.OLED_WIN_XY
    hz = spec.OLED_HINGE_Z
    z_lid = spec.TOTAL_H_LOW

    # Local coordinates relative to hinge axis (hx, oy, hz).
    door_w = (ox + spec.OLED_WIN_WH[0] * 0.5 + 0.0038) - (hx + 0.0014)
    door_h = spec.OLED_WIN_WH[1] + 0.0046
    leaf_x = 0.0014 + door_w * 0.5
    leaf_z = (z_lid + 0.0011) - hz

    door = _box_mesh("Enclosure_OLED_Door", (leaf_x, 0.0, leaf_z), (door_w, door_h, 0.0020))
    col.objects.link(door)

    # Center interlocking hinge knuckle + bridge arm + 1.8 mm filament-pin bore.
    _apply_bool(door, _cyl_y_mesh("_DoorKnuckle", (0.0, 0.0, 0.0), 0.0021, 0.0090), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorArm", (0.0020, 0.0, leaf_z), (0.0045, 0.0090, 0.0020)), "UNION", col)
    _apply_bool(door, _cyl_y_mesh("_DoorBore", (0.0, 0.0, 0.0), 0.0010, 0.014), "DIFFERENCE", col)

    # Right-edge raised thumb lift tab + bottom snap detent nub.
    rx = 0.0014 + door_w
    _apply_bool(door, _box_mesh("_DoorTab", (rx + 0.0016, 0.0, leaf_z + 0.0008), (0.0042, 0.0095, 0.0026)), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorSnapNub", (ox + spec.OLED_WIN_WH[0] * 0.5 + 0.0024 - hx, 0.0, leaf_z - 0.0012), (0.0011, 0.0062, 0.0010)), "UNION", col)

    door.location = (hx, oy, hz)
    door.data.materials.clear()
    door.data.materials.append(mat)
    return door

def create_solar_corner_locks(col, mat):
    # Build 4 detachable L-shaped corner retention latches that plug into lid sockets around the solar panel.
    sx, sy = spec.SOLAR_LID_XY
    hw, hh = spec.SOLAR_LID_WH[0] * 0.5, spec.SOLAR_LID_WH[1] * 0.5
    z_lid = spec.TOTAL_H_HIGH
    panel_h = spec.SOLAR_THICK + 0.0005
    lip_t = 0.0020
    leg_len = 0.0135
    wall_t = 0.0046
    overhang = 0.0036
    locks = []

    for tag, lx, ly in _solar_lock_socket_coords():
        # Signs point inward from the corner socket toward the solar panel center.
        ix = 1.0 if lx < sx else -1.0
        iy = 1.0 if ly < sy else -1.0
        cx = sx - ix * hw
        cy = sy - iy * hh

        # Vertical L-shaped outer corner wall hugging the solar frame (height = panel_h + lip_t).
        total_h = panel_h + lip_t
        zc = z_lid + total_h * 0.5
        wall_x = _box_mesh(f"Solar_Lock_{tag}", (cx - ix * (wall_t * 0.5), cy + iy * (leg_len * 0.5 - wall_t * 0.5), zc), (wall_t, leg_len + wall_t, total_h))
        col.objects.link(wall_x)
        wall_y = _box_mesh(f"_LockWY_{tag}", (cx + ix * (leg_len * 0.5 - wall_t * 0.5), cy - iy * (wall_t * 0.5), zc), (leg_len + wall_t, wall_t, total_h))
        _apply_bool(wall_x, wall_y, "UNION", col)

        # Top clamping lip overhanging the aluminum solar frame to lock panel vertically.
        zt = z_lid + panel_h + lip_t * 0.5
        lip_x = _box_mesh(f"_LockLipX_{tag}", (cx + ix * (overhang * 0.5 - wall_t * 0.5), cy + iy * (leg_len * 0.5 - wall_t * 0.5), zt), (overhang + wall_t, leg_len + wall_t, lip_t))
        _apply_bool(wall_x, lip_x, "UNION", col)
        lip_y = _box_mesh(f"_LockLipY_{tag}", (cx + ix * (leg_len * 0.5 - wall_t * 0.5), cy + iy * (overhang * 0.5 - wall_t * 0.5), zt), (leg_len + wall_t, overhang + wall_t, lip_t))
        _apply_bool(wall_x, lip_y, "UNION", col)

        # Downward detachable locking peg plugging cleanly into the matching lid corner socket (0.3 mm fit).
        peg = _box_mesh(f"_LockPeg_{tag}", (lx, ly, z_lid - 0.0012), (0.0038, 0.0038, 0.0032))
        _apply_bool(wall_x, peg, "UNION", col)

        wall_x.data.materials.clear()
        wall_x.data.materials.append(mat)
        locks.append(wall_x)
    return locks

def add_lid_labels(col, lid, door, accent_mat, light_mat):
    # Embossed crisp identification labels on the stepped low/high lid decks and horizontal OLED door.
    z_lo = spec.TOTAL_H_LOW + 0.0002
    z_hi = spec.TOTAL_H_HIGH + 0.0002
    specs = (
        ("Title", "SOILSENSE", (-0.044, 0.083, z_lo), 0.0050, lid, accent_mat),
        ("Scan", "SCAN", (spec.SCAN_BTN_XY[0], spec.SCAN_BTN_XY[1] - 0.0102, z_lo), 0.0026, lid, accent_mat),
        ("View", "VIEW", (spec.VIEW_BTN_XY[0], spec.VIEW_BTN_XY[1] - 0.0102, z_lo), 0.0026, lid, accent_mat),
        ("Temp", "TEMP", (-0.052, -0.091, z_lo), 0.0024, lid, accent_mat),
        ("Moist", "MOIST", (-0.026, -0.091, z_lo), 0.0024, lid, accent_mat),
        ("NPK", "NPK", (0.004, -0.091, z_hi), 0.0024, lid, accent_mat),
        ("PH", "pH BNC", (0.031, -0.091, z_hi), 0.0024, lid, accent_mat),
        ("Door", "OLED SHIELD", (0.016, 0.0, 0.0009), 0.0023, door, light_mat),
    )
    for tag, text, loc, size, parent, lmat in specs:
        fc = bpy.data.curves.new("Lbl_" + tag, type="FONT")
        fc.body = text
        fc.size = size
        fc.extrude = 0.00025
        fc.align_x = "CENTER"
        fc.align_y = "CENTER"
        obj = bpy.data.objects.new("LidLbl_" + tag, fc)
        obj.location = loc
        obj.data.materials.append(lmat)
        col.objects.link(obj)
        obj.parent = parent
