# Flat sleek lid with ruler-accurate OLED cradle, sun-shield hinge, 4-slot button pockets, and locks.
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

def _cyl_y_mesh(name, loc, radius, length, segs=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=length)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        v.co.x, v.co.y, v.co.z = x + loc[0], z + loc[1], -y + loc[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def _solar_lock_socket_coords():
    sx, sy = spec.SOLAR_LID_XY
    hw, hh = spec.SOLAR_LID_WH[0] * 0.5, spec.SOLAR_LID_WH[1] * 0.5
    return (
        ("TL", sx - hw - 0.0023, sy + hh + 0.0023),
        ("TR", sx + hw + 0.0023, sy + hh + 0.0023),
        ("BL", sx - hw - 0.0023, sy - hh - 0.0023),
        ("BR", sx + hw + 0.0023, sy - hh - 0.0023),
    )

def create_lid(col, mat):
    # Clean flat lid matching outer footprint (prints cleaner and cheaper at a 3D-printing shop).
    hl = spec.OUTER_L * 0.5
    lid = _box_mesh("Enclosure_Lid", (0.0, 0.0, spec.BASE_H + spec.LID_H * 0.5), (spec.OUTER_W, spec.OUTER_L, spec.LID_H))
    col.objects.link(lid)
    bev = lid.modifiers.new("LidBevel", "BEVEL")
    bev.width, bev.segments = 0.0009, 2
    bpy.context.view_layer.objects.active = lid
    lid.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bev.name)
    lid.select_set(False)

    # Alignment registration lips along left and right inner edges (0.35 mm/side clearance).
    lip_x = spec.INNER_W * 0.5 - spec.LIP_TOL - spec.LIP_THICK * 0.5
    for tag, sx in (("L", -lip_x), ("R", lip_x)):
        _apply_bool(lid, _box_mesh("_Lip_" + tag, (sx, 0.0, spec.BASE_H - spec.LIP_DEPTH * 0.5 + 0.0005), (spec.LIP_THICK, 0.140, spec.LIP_DEPTH + 0.001)), "UNION", col)

    # Two lid-mounted 13.6 x 12.6 mm button pockets (1.0 mm floor) + 4 oblong 2.2x3.2 mm pin slots each.
    pw, ph, pdep = spec.BTN_POCKET_W, spec.BTN_POCKET_H, spec.BTN_POCKET_DEPTH
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _box_mesh("_BtnPkt_" + bname, (bx, by, spec.TOTAL_H - pdep * 0.5 + 0.0005), (pw, ph, pdep + 0.001)), "DIFFERENCE", col)
        for idx, (dx, dy) in enumerate((
            (-spec.BTN_PIN_DX, spec.BTN_PIN_DY), (spec.BTN_PIN_DX, spec.BTN_PIN_DY),
            (-spec.BTN_PIN_DX, -spec.BTN_PIN_DY), (spec.BTN_PIN_DX, -spec.BTN_PIN_DY),
        )):
            _apply_bool(lid, _box_mesh(f"_BtnSlot_{bname}_{idx}", (bx + dx, by + dy, spec.BASE_H + 0.0005), (0.0022, 0.0032, 0.006)), "DIFFERENCE", col)

    # Horizontal 0.96" OLED underside cradle (30.0 x 30.0 mm inner for 28x28 PCB) + 25.5 x 17.5 mm window.
    px, py = spec.OLED_PCB_XY
    ox, oy = spec.OLED_WIN_XY
    ow, oh = spec.OLED_WIN_WH
    cradle_h = 0.0038
    z_cr = spec.BASE_H - cradle_h * 0.5 + 0.0004
    for tag, dx in (("L", -0.0160), ("R", 0.0160)):
        _apply_bool(lid, _box_mesh("_OLEDRail_" + tag, (px + dx, py, z_cr), (0.0020, 0.0306, cradle_h + 0.0008)), "UNION", col)
    _apply_bool(lid, _box_mesh("_OLEDStop", (px, py - 0.0161, z_cr), (0.0340, 0.0020, cradle_h + 0.0008)), "UNION", col)
    for idx, (dx, dy) in enumerate(((-0.0115, 0.0115), (0.0115, 0.0115), (-0.0115, -0.0115), (0.0115, -0.0115))):
        _apply_bool(lid, _cyl_mesh(f"_OLEDPin_{idx}", (px + dx, py + dy, z_cr), 0.00078, cradle_h + 0.0008, 18), "UNION", col)
    _apply_bool(lid, _box_mesh("_OLEDHdrRelief", (px, py + 0.0124, spec.BASE_H + 0.0006), (0.0130, 0.0040, 0.0020)), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_OLEDWin", (ox, oy, spec.BASE_H + 0.0012), (ow, oh, 0.008)), "DIFFERENCE", col)

    # Integral OLED sun-shield door hinge knuckles (2.30 mm shop-safe bore for 1.70 mm D-flat printed pin).
    hx, hz = spec.OLED_HINGE_X, spec.OLED_HINGE_Z
    for tag, dy in (("Top", 0.0074), ("Bot", -0.0074)):
        _apply_bool(lid, _cyl_y_mesh("_HingeK_" + tag, (hx, oy + dy, hz), 0.0025, 0.0038), "UNION", col)
        _apply_bool(lid, _box_mesh("_HingeBase_" + tag, (hx, oy + dy, spec.TOTAL_H + 0.0005), (0.0048, 0.0038, 0.0024)), "UNION", col)
    _apply_bool(lid, _cyl_y_mesh("_HingePinBore", (hx, oy, hz), 0.00115, 0.026), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_DoorDetent", (ox + ow * 0.5 + 0.0024, oy, spec.TOTAL_H - 0.0002), (0.0016, 0.0068, 0.0012)), "DIFFERENCE", col)

    # Right-deck solar cable pass-through slot and 4 corner lock plug-in sockets (0.35 mm/side fit).
    slx, sly = spec.SOLAR_SLOT_XY
    _apply_bool(lid, _box_mesh("_SolarWireSlot", (slx, sly, spec.BASE_H + 0.001), (0.0075, 0.0110, 0.008)), "DIFFERENCE", col)
    for tag, lx, ly in _solar_lock_socket_coords():
        _apply_bool(lid, _box_mesh("_LockSock_" + tag, (lx, ly, spec.BASE_H + 0.001), (0.0045, 0.0045, 0.008)), "DIFFERENCE", col)

    # Flush clamshell slot-closer tongues descending into the 4 bottom probe U-slots (0.35 mm/side fit).
    y_wall = -hl + spec.WALL * 0.5
    for sname, sx, sw, zc, hh, is_round in spec.PROBE_SLOTS:
        z_bot = (zc + hh * 0.35) if is_round else (zc + hh)
        th = (spec.BASE_H + 0.0008) - z_bot
        tongue = _box_mesh("_Plug_" + sname, (sx, y_wall, z_bot + th * 0.5), (sw - 0.0007, spec.WALL, th))
        _apply_bool(lid, tongue, "UNION", col)
        if is_round:
            _apply_bool(lid, _cyl_y_mesh("_PlugArc_" + sname, (sx, y_wall, zc), hh, spec.WALL * 2.5), "DIFFERENCE", col)

    # Four corner clearance holes + seats for the 4 printable M5.5x1.5 thumb screws.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        _apply_bool(lid, _cyl_mesh(f"_LidHole_{idx}", (bx, by, spec.TOTAL_H - 0.002), spec.LID_HOLE_R, 0.009, 32), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidSeat_{idx}", (bx, by, spec.TOTAL_H - 0.0001), spec.LID_CSINK_R, 0.0014, 28), "DIFFERENCE", col)

    lid.data.materials.clear()
    lid.data.materials.append(mat)
    return lid
