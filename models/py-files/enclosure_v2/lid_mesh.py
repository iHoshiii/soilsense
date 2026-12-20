# Stepped lid with curved downward button well, flush OLED shroud, door hinge, and lock sockets.
import math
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

def _frustum_box(name, loc, bot_wh, top_wh, h):
    # Tapered 4-sided frustum for smooth curved downward button recess walls.
    bm = bmesh.new()
    bw, bl = bot_wh[0] * 0.5, bot_wh[1] * 0.5
    tw, tl = top_wh[0] * 0.5, top_wh[1] * 0.5
    hz = h * 0.5
    b = [bm.verts.new((loc[0] + dx, loc[1] + dy, loc[2] - hz)) for dx, dy in ((-bw, -bl), (bw, -bl), (bw, bl), (-bw, bl))]
    t = [bm.verts.new((loc[0] + dx, loc[1] + dy, loc[2] + hz)) for dx, dy in ((-tw, -tl), (tw, -tl), (tw, tl), (-tw, tl))]
    bm.faces.new(list(reversed(b)))
    bm.faces.new(t)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((b[i], b[j], t[j], t[i]))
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

    # Curved downward button pocket over SCAN & VIEW so lid dips down close to the 6x6x5 mm tactile buttons.
    px, py = spec.BTN_POCKET_XY
    pw, pl = spec.BTN_POCKET_WH
    dip = spec.BTN_POCKET_DIP
    z_dip_floor = spec.BASE_H_LOW - dip
    boss = _frustum_box("_BtnWellBoss", (px, py, z_dip_floor + (dip + 0.001) * 0.5), (pw + 0.003, pl + 0.003), (pw + 0.009, pl + 0.009), dip + 0.001)
    _apply_bool(lid, boss, "UNION", col)
    recess = _frustum_box("_BtnWellRecess", (px, py, spec.TOTAL_H_LOW - dip * 0.5 + 0.0004), (pw - 0.002, pl - 0.002), (pw + 0.004, pl + 0.004), dip + 0.0008)
    _apply_bool(lid, recess, "DIFFERENCE", col)
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _cyl_mesh("_BtnHole_" + bname, (bx, by, spec.BASE_H_LOW - 0.001), spec.BTN_HOLE_R, 0.012), "DIFFERENCE", col)

    # Flush OLED screen shroud hugging down close to OLED glass + open viewing window.
    ox, oy = spec.OLED_WIN_XY
    ow, oh = spec.OLED_WIN_WH
    shroud = _box_mesh("_OLEDShroud", (ox, oy, spec.BASE_H_LOW - 0.0008), (ow + 0.0036, oh + 0.0036, 0.0024))
    _apply_bool(lid, shroud, "UNION", col)
    _apply_bool(lid, _box_mesh("_OLEDWin", (ox, oy, spec.BASE_H_LOW + 0.0005), (ow, oh, 0.010)), "DIFFERENCE", col)

    # Two integral OLED protective sun-shield hinge knuckles on left edge + detent groove on right edge.
    hx, hz = spec.OLED_HINGE_X, spec.OLED_HINGE_Z
    for tag, dy in (("Top", 0.0086), ("Bot", -0.0086)):
        _apply_bool(lid, _cyl_y_mesh("_HingeK_" + tag, (hx, oy + dy, hz), 0.0023, 0.0044), "UNION", col)
        _apply_bool(lid, _box_mesh("_HingeBase_" + tag, (hx, oy + dy, spec.TOTAL_H_LOW + 0.0005), (0.0044, 0.0044, 0.0022)), "UNION", col)
    _apply_bool(lid, _cyl_y_mesh("_HingePinBore", (hx, oy, hz), 0.0010, 0.028), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_DoorDetent", (ox + ow * 0.5 + 0.0024, oy, spec.TOTAL_H_LOW - 0.0002), (0.0014, 0.0070, 0.0012)), "DIFFERENCE", col)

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

    # Four corner M3 counterbored screw holes matched to local stepped height.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        zt = spec.profile_z(bx) + spec.LID_H
        _apply_bool(lid, _cyl_mesh(f"_LidHole_{idx}", (bx, by, zt - 0.002), spec.LID_HOLE_R, 0.009), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidCSink_{idx}", (bx, by, zt - 0.0003), spec.LID_CSINK_R, 0.0022), "DIFFERENCE", col)

    lid.data.materials.clear()
    lid.data.materials.append(mat)
    return lid

def create_short_button_caps(col, blue_mat, white_mat):
    # Compact 5.3 mm captive tactile button caps inside the curved downward button well (no tall stilts).
    z_stem = spec.FLOOR + 0.0004 + 0.0095 + 0.0050
    z_pocket_top = spec.TOTAL_H_LOW - spec.BTN_POCKET_DIP
    z_cap_top = z_pocket_top + 0.0012
    caps = []
    for bname, (bx, by), mat in (("Scan", spec.SCAN_BTN_XY, blue_mat), ("View", spec.VIEW_BTN_XY, white_mat)):
        flange = _cyl_mesh(f"BtnCap_{bname}", (bx, by, z_stem + 0.0007), spec.PLUNGER_R + 0.0011, 0.0014, 28)
        col.objects.link(flange)
        stem_h = z_cap_top - z_stem
        stem = _cyl_mesh(f"_Stem_{bname}", (bx, by, z_stem + stem_h * 0.5), spec.PLUNGER_R, stem_h, 28)
        _apply_bool(flange, stem, "UNION", col)
        flange.data.materials.clear()
        flange.data.materials.append(mat)
        caps.append(flange)
    return caps
