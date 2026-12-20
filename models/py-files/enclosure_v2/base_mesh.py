# Manifold 3D-printable base tray with walled bays, M3 bosses, and support-free U-slots.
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
    # Start with solid outer shell, hollow inner cavity, add dividers/bosses, then cut U-slots.
    base = _box_mesh("Enclosure_Base", (0.0, 0.0, spec.BASE_H * 0.5), (spec.OUTER_W, spec.OUTER_L, spec.BASE_H))
    col.objects.link(base)

    # Subtle 1.0 mm outer edge bevel for comfortable handheld grip.
    bev = base.modifiers.new("OuterBevel", "BEVEL")
    bev.width = 0.0012
    bev.segments = 2
    bpy.context.view_layer.objects.active = base
    base.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bev.name)
    base.select_set(False)

    # Hollow out the main interior cavity down to Z = FLOOR.
    cav = _box_mesh("_Cavity", (0.0, 0.0, spec.FLOOR + spec.INNER_H * 0.5 + 0.002), (spec.INNER_W, spec.INNER_L, spec.INNER_H + 0.004))
    _apply_bool(base, cav, "DIFFERENCE", col)

    # Add internal vertical center wall and two horizontal right-bay walls (height 26 mm for clean wire clearance).
    div_h = 0.026
    div_z = spec.FLOOR + div_h * 0.5 - 0.0005
    v_wall = _box_mesh("_DivV", (spec.DIV_X, 0.0, div_z), (spec.DIV, spec.INNER_L + 0.001, div_h + 0.001))
    _apply_bool(base, v_wall, "UNION", col)

    rw = spec.OUTER_W * 0.5 - spec.WALL - (spec.DIV_X + spec.DIV * 0.5)
    rx = spec.DIV_X + spec.DIV * 0.5 + rw * 0.5
    for tag, dy in (("Top", spec.DIV_Y_TOP), ("Bot", spec.DIV_Y_BOT)):
        h_wall = _box_mesh("_DivH_" + tag, (rx, dy, div_z), (rw + 0.002, spec.DIV, div_h + 0.001))
        _apply_bool(base, h_wall, "UNION", col)

    # Add 4 corner M3 screw bosses and breadboard retention stops.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        boss = _cyl_mesh(f"_Boss_{idx}", (bx, by, spec.FLOOR + spec.INNER_H * 0.5 - 0.0005), spec.BOSS_R, spec.INNER_H + 0.001)
        _apply_bool(base, boss, "UNION", col)
        hole = _cyl_mesh(f"_BossHole_{idx}", (bx, by, spec.BASE_H - 0.008), spec.BOSS_HOLE_R, 0.018)
        _apply_bool(base, hole, "DIFFERENCE", col)

    # Cable pass-through notches in internal divider walls (battery->PM, PM->breadboard, pH->breadboard).
    pass_cuts = (
        ("_Pass_BatPM", (0.036, spec.DIV_Y_TOP, spec.FLOOR + 0.020), (0.016, 0.008, 0.016)),
        ("_Pass_PMBB", (spec.DIV_X, -0.008, spec.FLOOR + 0.020), (0.008, 0.022, 0.016)),
        ("_Pass_PHBB", (spec.DIV_X, -0.064, spec.FLOOR + 0.020), (0.008, 0.024, 0.016)),
        ("_Pass_PMBot", (0.018, spec.DIV_Y_BOT, spec.FLOOR + 0.020), (0.016, 0.008, 0.016)),
    )
    for cname, cloc, cdims in pass_cuts:
        _apply_bool(base, _box_mesh(cname, cloc, cdims), "DIFFERENCE", col)

    # Bottom probe wall (-Y) top-open U-slots for BNC pH + 3 probe cables (100% support-free).
    y_bot_wall = -spec.OUTER_L * 0.5
    for sname, sx, sw, sdepth in spec.PROBE_SLOTS:
        cz = spec.BASE_H - sdepth * 0.5 + 0.002
        _apply_bool(base, _box_mesh("_Slot_" + sname, (sx, y_bot_wall, cz), (sw, spec.WALL * 3.0, sdepth + 0.004)), "DIFFERENCE", col)

    # Right power wall (+X): USB-C port, external microSD slot, and 4 cooling vents (solar enters top lid).
    x_r_wall = spec.OUTER_W * 0.5
    _apply_bool(base, _box_mesh("_Slot_USBC", (x_r_wall, spec.USBC_Y, spec.FLOOR + 0.011), (spec.WALL * 3.0, 0.013, 0.009)), "DIFFERENCE", col)
    _apply_bool(base, _box_mesh("_Slot_SDCard", (x_r_wall, spec.SD_SLOT_Y, spec.FLOOR + 0.0095), (spec.WALL * 3.0, 0.016, 0.0045)), "DIFFERENCE", col)
    for idx, vy in enumerate(spec.VENT_YS):
        _apply_bool(base, _box_mesh(f"_Vent_{idx}", (x_r_wall, vy, spec.FLOOR + 0.022), (spec.WALL * 3.0, 0.0028, 0.018)), "DIFFERENCE", col)

    base.data.materials.append(mat)
    return base
