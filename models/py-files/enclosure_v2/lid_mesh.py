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

def _solar_rail_specs():
    # Return (tag, side_sign, wall_x, anchor_x, cy) for 4 bolted C-channel edge rails.
    sx = spec.SOLAR_LID_XY[0]
    half_inner = spec.SOLAR_LID_WH[0] * 0.5 + 0.0008
    wall_t = 0.0045
    x_l_wall = sx - half_inner - wall_t * 0.5
    x_r_wall = sx + half_inner + wall_t * 0.5
    anc_l = sx - half_inner + 0.0060
    anc_r = sx + half_inner - 0.0060
    y_top, y_bot = spec.SOLAR_RAIL_Y
    return (
        ("TL", 1.0, x_l_wall, anc_l, y_top),
        ("TR", -1.0, x_r_wall, anc_r, y_top),
        ("BL", 1.0, x_l_wall, anc_l, y_bot),
        ("BR", -1.0, x_r_wall, anc_r, y_bot),
    )

def _solar_lock_socket_coords():
    # One anti-spin square socket + one underside M5.5 screw hole per rail (clear of alignment lips).
    dy = spec.SOLAR_RAIL_PEG_DY
    pegs = tuple((tag, px, cy + dy) for tag, _, _, px, cy in _solar_rail_specs())
    screws = tuple((tag, px, cy - dy) for tag, _, _, px, cy in _solar_rail_specs())
    return pegs, screws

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

    # Two horizontal lid-mounted 12.6 x 13.6 mm button pockets (1.0 mm floor) + 4 oblong pin slots each.
    pw, ph, pdep = spec.BTN_POCKET_W, spec.BTN_POCKET_H, spec.BTN_POCKET_DEPTH
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _box_mesh("_BtnPkt_" + bname, (bx, by, spec.TOTAL_H - pdep * 0.5 + 0.0005), (pw, ph, pdep + 0.001)), "DIFFERENCE", col)
        for idx, (dx, dy) in enumerate((
            (-spec.BTN_PIN_DX, spec.BTN_PIN_DY), (spec.BTN_PIN_DX, spec.BTN_PIN_DY),
            (-spec.BTN_PIN_DX, -spec.BTN_PIN_DY), (spec.BTN_PIN_DX, -spec.BTN_PIN_DY),
        )):
            _apply_bool(lid, _box_mesh(f"_BtnSlot_{bname}_{idx}", (bx + dx, by + dy, spec.BASE_H + 0.0005), (0.0032, 0.0022, 0.006)), "DIFFERENCE", col)

    # Top-mounted KCD11 ON/OFF rocker switch cutout (14.2 x 9.2 mm + 1.0 mm underside recess -> 1.5 mm snap flange).
    swx, swy = spec.PWR_SW_XY
    _apply_bool(lid, _box_mesh("_Slot_PwrSw", (swx, swy, spec.BASE_H + 0.001), (spec.PWR_SW_H, spec.PWR_SW_W, 0.008)), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_Slot_PwrSwSnap", (swx, swy, spec.BASE_H + 0.0002), (spec.PWR_SW_H + 0.0042, spec.PWR_SW_W, 0.0016)), "DIFFERENCE", col)

    # Landscape 0.96" OLED underside pocket (30x30 mm, pins at +X) + 2 threaded M5.5 bosses along Y.
    from .screws_mesh import cut_threaded_hole_axis
    px, py = spec.OLED_PCB_XY
    ox, oy = spec.OLED_WIN_XY
    ow, oh = spec.OLED_WIN_WH
    cradle_h = 0.0038
    z_cr = spec.BASE_H - cradle_h * 0.5 + 0.0004
    for tag, dy in (("Bot", -0.0160), ("Top", 0.0160)):
        _apply_bool(lid, _box_mesh("_OLEDRail_" + tag, (px, py + dy, z_cr), (0.0306, 0.0020, cradle_h + 0.0008)), "UNION", col)
    _apply_bool(lid, _box_mesh("_OLEDStop", (px - 0.0161, py, z_cr), (0.0020, 0.0340, cradle_h + 0.0008)), "UNION", col)
    for tag, by in (("R", py - 0.0215), ("L", py + 0.0215)):
        _apply_bool(lid, _cyl_mesh("_OLEDBoss_" + tag, (px - 0.0020, by, spec.BASE_H - 0.0031), 0.0050, 0.0070, 28), "UNION", col)
        cut_threaded_hole_axis(lid, col, "_OLEDThr_" + tag, (px - 0.0020, by, spec.BASE_H - 0.0076), (px - 0.0020, by, spec.BASE_H - 0.0004))
    _apply_bool(lid, _box_mesh("_OLEDHdrRelief", (px + 0.0124, py, spec.BASE_H + 0.0006), (0.0040, 0.0130, 0.0020)), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_OLEDWin", (ox, oy, spec.BASE_H + 0.0012), (ow, oh, 0.008)), "DIFFERENCE", col)

    # Top-hinged flip-up OLED sun-shield knuckles (parallel to Y at +X edge of OLED window).
    hx, hz = spec.OLED_HINGE_X, spec.OLED_HINGE_Z
    for tag, dy, klen in (("Top", 0.0078, 0.0044), ("Bot", -0.0080, 0.0048)):
        _apply_bool(lid, _cyl_y_mesh("_HingeK_" + tag, (hx, oy + dy, hz), 0.0036, klen), "UNION", col)
        _apply_bool(lid, _box_mesh("_HingeBase_" + tag, (hx, oy + dy, spec.TOTAL_H + 0.0018), (0.0070, klen, 0.0044)), "UNION", col)
    _apply_bool(lid, _cyl_y_mesh("_HingeTopBore", (hx, oy + 0.0078, hz), 0.00230, 0.0080), "DIFFERENCE", col)
    cut_threaded_hole_axis(
        lid, col, "_HingeBotThread",
        (hx, oy - 0.0050, hz), (hx, oy - 0.0114, hz),
        r_min=0.00175, r_maj=0.00230, pitch=0.0014,
    )
    _apply_bool(lid, _box_mesh("_DoorDetent", (ox - ow * 0.5 - 0.0024, oy, spec.TOTAL_H - 0.0002), (0.0016, 0.0068, 0.0012)), "DIFFERENCE", col)

    # Right-deck solar cable pass-through slot, 4 anti-spin rail sockets, and 4 underside rail screw holes.
    slx, sly = spec.SOLAR_SLOT_XY
    _apply_bool(lid, _box_mesh("_SolarWireSlot", (slx, sly, spec.BASE_H + 0.001), (0.0080, 0.0120, 0.008)), "DIFFERENCE", col)
    peg_coords, scr_coords = _solar_lock_socket_coords()
    for tag, lx, ly in peg_coords:
        _apply_bool(lid, _box_mesh("_LockSock_" + tag, (lx, ly, spec.BASE_H + 0.001), (0.0045, 0.0045, 0.008)), "DIFFERENCE", col)
    for tag, sx, sy in scr_coords:
        _apply_bool(lid, _cyl_mesh("_RailScrHole_" + tag, (sx, sy, spec.BASE_H + 0.001), spec.LID_HOLE_R, 0.009, 28), "DIFFERENCE", col)

    # Four corner clearance holes + seats for the 4 printable M5.5x1.5 thumb screws.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        _apply_bool(lid, _cyl_mesh(f"_LidHole_{idx}", (bx, by, spec.TOTAL_H - 0.002), spec.LID_HOLE_R, 0.009, 32), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidSeat_{idx}", (bx, by, spec.TOTAL_H - 0.0001), spec.LID_CSINK_R, 0.0014, 28), "DIFFERENCE", col)

    lid.data.materials.clear()
    lid.data.materials.append(mat)
    return lid
