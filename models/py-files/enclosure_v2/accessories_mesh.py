# Hinged OLED protective sun-shield door, printable hinge pin, and 4 detachable solar corner locks.
import math
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh
from .lid_mesh import _cyl_y_mesh, _solar_lock_socket_coords

def create_oled_door(col, mat):
    # Hinged sun-shield door with pivot directly on the hinge axis for smooth opening in Blender.
    hx, (ox, oy), hz, z_lid = spec.OLED_HINGE_X, spec.OLED_WIN_XY, spec.OLED_HINGE_Z, spec.TOTAL_H
    door_w = (ox + spec.OLED_WIN_WH[0] * 0.5 + 0.0038) - (hx + 0.0014)
    door_h = spec.OLED_WIN_WH[1] + 0.0046
    leaf_x = 0.0014 + door_w * 0.5
    leaf_z = (z_lid + 0.0011) - hz

    door = _box_mesh("Enclosure_OLED_Door", (leaf_x, 0.0, leaf_z), (door_w, door_h, 0.0020))
    col.objects.link(door)

    # Center interlocking hinge knuckle (0.45 mm side gap, 2.30 mm bore for 1.70 mm pin).
    _apply_bool(door, _cyl_y_mesh("_DoorKnuckle", (0.0, 0.0, 0.0), 0.0024, 0.0101), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorArm", (0.0020, 0.0, leaf_z), (0.0046, 0.0097, 0.0020)), "UNION", col)
    _apply_bool(door, _cyl_y_mesh("_DoorBore", (0.0, 0.0, 0.0), 0.00115, 0.015), "DIFFERENCE", col)

    rx = 0.0014 + door_w
    _apply_bool(door, _box_mesh("_DoorTab", (rx + 0.0016, 0.0, leaf_z + 0.0008), (0.0042, 0.0095, 0.0026)), "UNION", col)
    _apply_bool(door, _box_mesh("_DoorSnapNub", (ox + spec.OLED_WIN_WH[0] * 0.5 + 0.0024 - hx, 0.0, leaf_z - 0.0012), (0.0011, 0.0062, 0.0010)), "UNION", col)

    door.location = (hx, oy, hz)
    door.data.materials.clear()
    door.data.materials.append(mat)
    return door

def create_solar_corner_locks(col, mat):
    # Four detachable L-shaped corner latches plugging into the lid sockets (0.35 mm/side fit).
    sx, sy = spec.SOLAR_LID_XY
    hw, hh = spec.SOLAR_LID_WH[0] * 0.5, spec.SOLAR_LID_WH[1] * 0.5
    z_lid, panel_h, lip_t, leg_len, wall_t, overhang = spec.TOTAL_H, spec.SOLAR_THICK + 0.0010, 0.0020, 0.0135, 0.0046, 0.0036
    locks = []
    for tag, lx, ly in _solar_lock_socket_coords():
        ix, iy = (1.0 if lx < sx else -1.0), (1.0 if ly < sy else -1.0)
        cx, cy = sx - ix * hw, sy - iy * hh
        total_h = panel_h + lip_t
        zc, zt = z_lid + total_h * 0.5, z_lid + panel_h + lip_t * 0.5
        wall_x = _box_mesh(f"Solar_Lock_{tag}", (cx - ix * (wall_t * 0.5), cy + iy * (leg_len * 0.5 - wall_t * 0.5), zc), (wall_t, leg_len + wall_t, total_h))
        col.objects.link(wall_x)
        _apply_bool(wall_x, _box_mesh(f"_LockWY_{tag}", (cx + ix * (leg_len * 0.5 - wall_t * 0.5), cy - iy * (wall_t * 0.5), zc), (leg_len + wall_t, wall_t, total_h)), "UNION", col)
        _apply_bool(wall_x, _box_mesh(f"_LockLipX_{tag}", (cx + ix * (overhang * 0.5 - wall_t * 0.5), cy + iy * (leg_len * 0.5 - wall_t * 0.5), zt), (overhang + wall_t, leg_len + wall_t, lip_t)), "UNION", col)
        _apply_bool(wall_x, _box_mesh(f"_LockLipY_{tag}", (cx + ix * (leg_len * 0.5 - wall_t * 0.5), cy + iy * (overhang * 0.5 - wall_t * 0.5), zt), (leg_len + wall_t, overhang + wall_t, lip_t)), "UNION", col)
        _apply_bool(wall_x, _box_mesh(f"_LockPeg_{tag}", (lx, ly, z_lid - 0.0012), (0.0038, 0.0038, 0.0032)), "UNION", col)
        wall_x.data.materials.clear()
        wall_x.data.materials.append(mat)
        locks.append(wall_x)
    return locks

def add_lid_labels(col, lid, door, accent_mat, light_mat):
    # Embossed crisp identification labels on the flat sleek lid and horizontal OLED shield door.
    z_top = spec.TOTAL_H + 0.0002
    specs = (
        ("Title", "SOILSENSE", (-0.050, 0.084, z_top), 0.0052, lid, accent_mat),
        ("Scan", "SCAN", (spec.SCAN_BTN_XY[0], spec.SCAN_BTN_XY[1] - 0.0110, z_top), 0.0026, lid, accent_mat),
        ("View", "VIEW", (spec.VIEW_BTN_XY[0], spec.VIEW_BTN_XY[1] - 0.0110, z_top), 0.0026, lid, accent_mat),
        ("Temp", "TEMP", (-0.060, -0.091, z_top), 0.0024, lid, accent_mat),
        ("Moist", "MOIST", (-0.034, -0.091, z_top), 0.0024, lid, accent_mat),
        ("NPK", "NPK", (-0.002, -0.091, z_top), 0.0024, lid, accent_mat),
        ("PH", "pH BNC", (0.029, -0.091, z_top), 0.0024, lid, accent_mat),
        ("Door", "OLED SHIELD", (0.016, 0.0, 0.0009), 0.0023, door, light_mat),
    )
    for tag, text, loc, size, parent, lmat in specs:
        fc = bpy.data.curves.new("Lbl_" + tag, type="FONT")
        fc.body, fc.size, fc.extrude = text, size, 0.00025
        fc.align_x, fc.align_y = "CENTER", "CENTER"
        obj = bpy.data.objects.new("LidLbl_" + tag, fc)
        obj.location = loc
        obj.data.materials.append(lmat)
        col.objects.link(obj)
        obj.parent = parent

def create_hinge_pin(col, mat, name="OLED_Hinge_Pin"):
    # Printable 1.70 mm D-flat hinge pin with 3.4 mm stop cap (0.30 mm radial clearance in 2.30 mm bore).
    segs, r_pin, r_cap, z_flat, pin_len, cap_len = 20, 0.00085, 0.00170, -0.00068, 0.0198, 0.0016
    def _d_ring(yv, rv):
        return [(rv * math.cos(2 * math.pi * i / segs), yv, max(z_flat, rv * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
    y0, y1 = -pin_len * 0.5, pin_len * 0.5
    rings = [_d_ring(y0, r_pin), _d_ring(y1 - 0.0001, r_pin), _d_ring(y1, r_cap), _d_ring(y1 + cap_len, r_cap)]
    bm = bmesh.new()
    va, vb = bm.verts.new((0.0, y0, 0.0)), bm.verts.new((0.0, y1 + cap_len, 0.0))
    rv = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((va, rv[0][i], rv[0][j]))
        bm.faces.new((vb, rv[-1][j], rv[-1][i]))
    for r in range(len(rv) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((rv[r][i], rv[r + 1][j], rv[r][j]))
            bm.faces.new((rv[r][i], rv[r + 1][i], rv[r + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    pin = bpy.data.objects.new(name, mesh)
    pin.location = (spec.OLED_HINGE_X, spec.OLED_WIN_XY[1], spec.OLED_HINGE_Z)
    pin.data.materials.append(mat)
    col.objects.link(pin)
    return pin
