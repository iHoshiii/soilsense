# Stepped lid with underside OLED cradle, sun-shield hinge, 4-hole button pockets, and lock sockets.
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh, _extrude_xz_profile, _ramp_xs

def _cyl_y_mesh(name, loc, radius, length, segs=24):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=length)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        v.co.x = x + loc[0]
        v.co.y = z + loc[1]
        v.co.z = -y + loc[2]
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
    # Build uniform-thickness stepped shell matching base stair profile.
    hw = spec.OUTER_W * 0.5
    hl = spec.OUTER_L * 0.5
    xs = _ramp_xs(-hw, hw, 12)
    bot_pts = [(x, spec.profile_z(x)) for x in xs]
    top_pts = [(x, spec.profile_z(x) + spec.LID_H) for x in reversed(xs)]
    lid = _extrude_xz_profile("Enclosure_Lid", bot_pts + top_pts, -hl, hl)
    col.objects.link(lid)

    # Alignment registration tabs on left-low and right-high undersides (0.35 mm fit clearance).
    lip_x_l = -(spec.INNER_W * 0.5 - spec.LIP_TOL - spec.LIP_THICK * 0.5)
    lip_x_r = spec.INNER_W * 0.5 - spec.LIP_TOL - spec.LIP_THICK * 0.5
    _apply_bool(lid, _box_mesh("_LipL", (lip_x_l, 0.0, spec.BASE_H_LOW - spec.LIP_DEPTH * 0.5 + 0.0005), (spec.LIP_THICK, 0.140, spec.LIP_DEPTH + 0.001)), "UNION", col)
    _apply_bool(lid, _box_mesh("_LipR", (lip_x_r, 0.0, spec.BASE_H_HIGH - spec.LIP_DEPTH * 0.5 + 0.0005), (spec.LIP_THICK, 0.140, spec.LIP_DEPTH + 0.001)), "UNION", col)

    # Two lid-mounted 12x12 mm button pockets (1.0 mm thin floor) with 4 pin through-holes each for wiring.
    psq = spec.BTN_POCKET_SQ
    pdep = spec.BTN_POCKET_DEPTH
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _box_mesh("_BtnPkt_" + bname, (bx, by, spec.TOTAL_H_LOW - pdep * 0.5 + 0.0005), (psq, psq, pdep + 0.001)), "DIFFERENCE", col)
        for idx, (dx, dy) in enumerate((
            (-spec.BTN_PIN_DX, spec.BTN_PIN_DY), (spec.BTN_PIN_DX, spec.BTN_PIN_DY),
            (-spec.BTN_PIN_DX, -spec.BTN_PIN_DY), (spec.BTN_PIN_DX, -spec.BTN_PIN_DY),
        )):
            _apply_bool(lid, _cyl_mesh(f"_BtnPin_{bname}_{idx}", (bx + dx, by + dy, spec.BASE_H_LOW + 0.0005), spec.BTN_PIN_R, 0.006, 18), "DIFFERENCE", col)

    # Horizontal 0.96" OLED underside cradle (2 side walls + bottom stop + 4 M2 corner pins) + window cutout.
    px, py = spec.OLED_PCB_XY
    ox, oy = spec.OLED_WIN_XY
    ow, oh = spec.OLED_WIN_WH
    cradle_h = 0.0036
    z_cr = spec.BASE_H_LOW - cradle_h * 0.5 + 0.0004
    for tag, dx in (("L", -0.0150), ("R", 0.0150)):
        _apply_bool(lid, _box_mesh("_OLEDRail_" + tag, (px + dx, py, z_cr), (0.0020, 0.0286, cradle_h + 0.0008)), "UNION", col)
    _apply_bool(lid, _box_mesh("_OLEDStop", (px, py - 0.0151, z_cr), (0.0320, 0.0020, cradle_h + 0.0008)), "UNION", col)
    for idx, (dx, dy) in enumerate(((-0.0115, 0.0115), (0.0115, 0.0115), (-0.0115, -0.0115), (0.0115, -0.0115))):
        _apply_bool(lid, _cyl_mesh(f"_OLEDPin_{idx}", (px + dx, py + dy, z_cr), 0.00085, cradle_h + 0.0008, 18), "UNION", col)
    # Underside relief groove above the 4 OLED header solder joints (GND, VCC, SCL, SDA) so glass sits flat.
    _apply_bool(lid, _box_mesh("_OLEDHdrRelief", (px, py + 0.0124, spec.BASE_H_LOW + 0.0006), (0.0124, 0.0038, 0.0020)), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_OLEDWin", (ox, oy, spec.BASE_H_LOW + 0.0012), (ow, oh, 0.008)), "DIFFERENCE", col)

    # Integral OLED sun-shield door hinge knuckles on left edge of horizontal window + right detent groove.
    hx, hz = spec.OLED_HINGE_X, spec.OLED_HINGE_Z
    for tag, dy in (("Top", 0.0068), ("Bot", -0.0068)):
        _apply_bool(lid, _cyl_y_mesh("_HingeK_" + tag, (hx, oy + dy, hz), 0.0022, 0.0038), "UNION", col)
        _apply_bool(lid, _box_mesh("_HingeBase_" + tag, (hx, oy + dy, spec.TOTAL_H_LOW + 0.0005), (0.0042, 0.0038, 0.0022)), "UNION", col)
    _apply_bool(lid, _cyl_y_mesh("_HingePinBore", (hx, oy, hz), 0.0010, 0.024), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_DoorDetent", (ox + ow * 0.5 + 0.0024, oy, spec.TOTAL_H_LOW - 0.0002), (0.0014, 0.0065, 0.0012)), "DIFFERENCE", col)

    # Right high-deck solar cable pass-through slot and 4 corner lock plug-in sockets.
    slx, sly = spec.SOLAR_SLOT_XY
    _apply_bool(lid, _box_mesh("_SolarWireSlot", (slx, sly, spec.BASE_H_HIGH + 0.001), (0.0075, 0.0110, 0.008)), "DIFFERENCE", col)
    for tag, lx, ly in _solar_lock_socket_coords():
        _apply_bool(lid, _box_mesh("_LockSock_" + tag, (lx, ly, spec.BASE_H_HIGH + 0.001), (0.0044, 0.0044, 0.008)), "DIFFERENCE", col)

    # Clamshell slot-closer tongues descending from lid into the 4 bottom probe U-slots for snug ports.
    y_wall = -hl + spec.WALL * 0.5
    for sname, sx, sw, zc, hh, is_round in spec.PROBE_SLOTS:
        z_rim = spec.profile_z(sx)
        z_bot = (zc + hh * 0.35) if is_round else (zc + hh)
        th = (z_rim + 0.0008) - z_bot
        tongue = _box_mesh("_Plug_" + sname, (sx, y_wall, z_bot + th * 0.5), (sw - 0.0006, spec.WALL, th))
        _apply_bool(lid, tongue, "UNION", col)
        if is_round:
            _apply_bool(lid, _cyl_y_mesh("_PlugArc_" + sname, (sx, y_wall, zc), hh, spec.WALL * 2.5), "DIFFERENCE", col)

    # Four corner clearance holes + shallow seat recesses for the printable M5.5x1.5 thumb screws.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        zt = spec.profile_z(bx) + spec.LID_H
        _apply_bool(lid, _cyl_mesh(f"_LidHole_{idx}", (bx, by, zt - 0.002), spec.LID_HOLE_R, 0.009), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidSeat_{idx}", (bx, by, zt - 0.0001), spec.LID_CSINK_R, 0.0014), "DIFFERENCE", col)

    lid.data.materials.clear()
    lid.data.materials.append(mat)
    return lid
