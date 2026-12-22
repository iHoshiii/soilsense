# Sleek uniform-height manifold base tray with threaded bosses, hidden strain relief, and clamshell ports.
import bpy
import bmesh
from . import spec

def _box_mesh(name, loc, dims):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * dims[0] + loc[0]
        v.co.y = v.co.y * dims[1] + loc[1]
        v.co.z = v.co.z * dims[2] + loc[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def _cyl_mesh(name, loc, radius, depth, segs=32):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    for v in bm.verts:
        v.co.x += loc[0]
        v.co.y += loc[1]
        v.co.z += loc[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def _apply_bool(target, tool_obj, op, col):
    col.objects.link(tool_obj)
    mod = target.modifiers.new("Bool_" + tool_obj.name, "BOOLEAN")
    mod.operation = op
    mod.solver = "EXACT"
    mod.object = tool_obj
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    target.select_set(False)
    mesh = tool_obj.data
    bpy.data.objects.remove(tool_obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)

def create_base_tray(col, mat):
    # Clean beveled outer shell with 37 mm interior cavity height for 30+ mm breadboard DuPont plugs.
    hw, hl = spec.OUTER_W * 0.5, spec.OUTER_L * 0.5
    base = _box_mesh("Enclosure_Base", (0.0, 0.0, spec.BASE_H * 0.5), (spec.OUTER_W, spec.OUTER_L, spec.BASE_H))
    col.objects.link(base)
    bev = base.modifiers.new("OuterBevel", "BEVEL")
    bev.width, bev.segments = 0.0014, 2
    bpy.context.view_layer.objects.active = base
    base.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bev.name)
    base.select_set(False)

    cav = _box_mesh("_Cavity", (0.0, 0.0, spec.FLOOR + spec.INNER_H * 0.5 + 0.002), (spec.INNER_W, spec.INNER_L, spec.INNER_H + 0.004))
    _apply_bool(base, cav, "DIFFERENCE", col)

    # Internal dividers separating left breadboard bay (64 mm) and 3 spacious right bays (97.6 mm wide).
    div_h = 0.025
    div_z = spec.FLOOR + div_h * 0.5 - 0.0005
    _apply_bool(base, _box_mesh("_DivV", (spec.DIV_X, 0.0, div_z), (spec.DIV, spec.INNER_L + 0.001, div_h + 0.001)), "UNION", col)
    rw = hw - spec.WALL - (spec.DIV_X + spec.DIV * 0.5)
    rx = spec.DIV_X + spec.DIV * 0.5 + rw * 0.5
    for tag, dy in (("Top", spec.DIV_Y_TOP), ("Bot", spec.DIV_Y_BOT)):
        _apply_bool(base, _box_mesh("_DivH_" + tag, (rx, dy, div_z), (rw + 0.002, spec.DIV, div_h + 0.001)), "UNION", col)

    # Four corner screw bosses with shop-safe M5.5x1.5 internal helical screw tracks.
    from .screws_mesh import cut_threaded_hole
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        boss = _cyl_mesh(f"_Boss_{idx}", (bx, by, spec.FLOOR + spec.INNER_H * 0.5 - 0.0005), spec.BOSS_R, spec.INNER_H + 0.001)
        _apply_bool(base, boss, "UNION", col)
        cut_threaded_hole(base, col, f"_BossThread_{idx}", bx, by, spec.BASE_H, 0.0135)

    # Internal divider wire pass-through notches.
    pass_cuts = (
        ("_Pass_BatPM", (0.034, spec.DIV_Y_TOP, spec.FLOOR + 0.019), (0.018, 0.008, 0.016)),
        ("_Pass_PMBB", (spec.DIV_X, -0.006, spec.FLOOR + 0.019), (0.008, 0.024, 0.016)),
        ("_Pass_PHBB", (spec.DIV_X, -0.064, spec.FLOOR + 0.019), (0.008, 0.026, 0.016)),
        ("_Pass_PMBot", (0.020, spec.DIV_Y_BOT, spec.FLOOR + 0.019), (0.018, 0.008, 0.016)),
    )
    for cname, cloc, cdims in pass_cuts:
        _apply_bool(base, _box_mesh(cname, cloc, cdims), "DIFFERENCE", col)

    # Smooth flush bottom probe wall (-Y) snug U-slots with rounded cradles (sealed from above by lid).
    for sname, sx, sw, zc, hh, is_round in spec.PROBE_SLOTS:
        z_rect_bot = zc if is_round else (zc - hh)
        sh = (spec.BASE_H + 0.003) - z_rect_bot
        _apply_bool(base, _box_mesh("_Slot_" + sname, (sx, -hl, z_rect_bot + sh * 0.5), (sw, spec.WALL * 3.0, sh)), "DIFFERENCE", col)
        if is_round:
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=hh, radius2=hh, depth=spec.WALL * 3.0)
            for v in bm.verts:
                x, y, z = v.co.x, v.co.y, v.co.z
                v.co.x, v.co.y, v.co.z = x + sx, z - hl, -y + zc
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh = bpy.data.meshes.new("_SlotArc_" + sname)
            bm.to_mesh(mesh)
            bm.free()
            _apply_bool(base, bpy.data.objects.new("_SlotArc_" + sname, mesh), "DIFFERENCE", col)

    # Right power wall (+X): USB-C, external microSD slot, and 4 cooling vents.
    _apply_bool(base, _box_mesh("_Slot_USBC", (hw, spec.USBC_Y, spec.FLOOR + 0.011), (spec.WALL * 3.0, 0.013, 0.009)), "DIFFERENCE", col)
    _apply_bool(base, _box_mesh("_Slot_SDCard", (hw, spec.SD_SLOT_Y, spec.FLOOR + 0.0095), (spec.WALL * 3.0, 0.016, 0.0045)), "DIFFERENCE", col)
    for idx, vy in enumerate(spec.VENT_YS):
        _apply_bool(base, _box_mesh(f"_Vent_{idx}", (hw, vy, spec.FLOOR + 0.023), (spec.WALL * 3.0, 0.0028, 0.018)), "DIFFERENCE", col)

    # Hidden internal strain-relief grip pegs + floor zip-tie loops (zero ugly exterior clamps).
    from .strain_relief import add_internal_strain_relief
    add_internal_strain_relief(base, col)
    base.data.materials.clear()
    base.data.materials.append(mat)
    return base
