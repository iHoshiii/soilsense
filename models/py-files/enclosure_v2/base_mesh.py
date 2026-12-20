# Manifold 3D-printable stepped base tray with smooth stair walls, M3 bosses, and U-slots.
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

def _extrude_xz_profile(name, pts_xz, y0, y1):
    # Extrude a closed 2D X-Z polygon cleanly from y0 to y1 into a watertight manifold solid.
    bm = bmesh.new()
    front = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    back = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def _ramp_xs(x_left, x_right, steps=12):
    xs = [x_left]
    for i in range(steps + 1):
        xs.append(spec.RAMP_X0 + (spec.RAMP_X1 - spec.RAMP_X0) * (i / steps))
    xs.append(x_right)
    return xs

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
    # Extrude stepped outer shell, hollow stepped cavity, add dividers/bosses, then cut slots.
    hw = spec.OUTER_W * 0.5
    hl = spec.OUTER_L * 0.5
    xs = _ramp_xs(-hw, hw, 12)
    outer_pts = [(-hw, 0.0)] + [(x, spec.profile_z(x)) for x in xs] + [(hw, 0.0)]
    base = _extrude_xz_profile("Enclosure_Base", outer_pts, -hl, hl)
    col.objects.link(base)

    # Hollow stepped interior cavity down to Z = FLOOR.
    ihw = spec.INNER_W * 0.5
    ihl = spec.INNER_L * 0.5
    ixs = _ramp_xs(-ihw, ihw, 12)
    cav_pts = [(-ihw, spec.FLOOR)] + [(x, spec.profile_z(x) + 0.005) for x in ixs] + [(ihw, spec.FLOOR)]
    _apply_bool(base, _extrude_xz_profile("_Cavity", cav_pts, -ihl, ihl), "DIFFERENCE", col)

    # Internal vertical center wall and two horizontal right-bay walls (height 21 mm for ramp clearance).
    div_h = 0.021
    div_z = spec.FLOOR + div_h * 0.5 - 0.0005
    _apply_bool(base, _box_mesh("_DivV", (spec.DIV_X, 0.0, div_z), (spec.DIV, spec.INNER_L + 0.001, div_h + 0.001)), "UNION", col)
    rw = hw - spec.WALL - (spec.DIV_X + spec.DIV * 0.5)
    rx = spec.DIV_X + spec.DIV * 0.5 + rw * 0.5
    for tag, dy in (("Top", spec.DIV_Y_TOP), ("Bot", spec.DIV_Y_BOT)):
        _apply_bool(base, _box_mesh("_DivH_" + tag, (rx, dy, div_z), (rw + 0.002, spec.DIV, div_h + 0.001)), "UNION", col)

    # Four corner M3 screw bosses matched to local stepped rim height (low on left, high on right).
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        z_top = spec.profile_z(bx)
        bh = z_top - spec.FLOOR
        boss = _cyl_mesh(f"_Boss_{idx}", (bx, by, spec.FLOOR + bh * 0.5 - 0.0005), spec.BOSS_R, bh + 0.001)
        _apply_bool(base, boss, "UNION", col)
        hole = _cyl_mesh(f"_BossHole_{idx}", (bx, by, z_top - 0.007), spec.BOSS_HOLE_R, 0.016)
        _apply_bool(base, hole, "DIFFERENCE", col)

    # Internal divider wire pass-through notches.
    pass_cuts = (
        ("_Pass_BatPM", (0.036, spec.DIV_Y_TOP, spec.FLOOR + 0.016), (0.016, 0.008, 0.014)),
        ("_Pass_PMBB", (spec.DIV_X, -0.008, spec.FLOOR + 0.016), (0.008, 0.022, 0.014)),
        ("_Pass_PHBB", (spec.DIV_X, -0.064, spec.FLOOR + 0.016), (0.008, 0.024, 0.014)),
        ("_Pass_PMBot", (0.018, spec.DIV_Y_BOT, spec.FLOOR + 0.016), (0.016, 0.008, 0.014)),
    )
    for cname, cloc, cdims in pass_cuts:
        _apply_bool(base, _box_mesh(cname, cloc, cdims), "DIFFERENCE", col)

    # Bottom probe wall (-Y) snug U-slots with rounded cable cradles (sealed from above by lid tongues).
    for sname, sx, sw, zc, hh, is_round in spec.PROBE_SLOTS:
        z_top = spec.profile_z(sx) + 0.003
        z_rect_bot = zc if is_round else (zc - hh)
        sh = z_top - z_rect_bot
        _apply_bool(base, _box_mesh("_Slot_" + sname, (sx, -hl, z_rect_bot + sh * 0.5), (sw, spec.WALL * 3.0, sh)), "DIFFERENCE", col)
        if is_round:
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=28, radius1=hh, radius2=hh, depth=spec.WALL * 3.0)
            for v in bm.verts:
                x, y, z = v.co.x, v.co.y, v.co.z
                v.co.x = x + sx
                v.co.y = z - hl
                v.co.z = -y + zc
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh = bpy.data.meshes.new("_SlotArc_" + sname)
            bm.to_mesh(mesh)
            bm.free()
            _apply_bool(base, bpy.data.objects.new("_SlotArc_" + sname, mesh), "DIFFERENCE", col)

    # Right power wall (+X): USB-C, external microSD slot, and 4 cooling vents.
    _apply_bool(base, _box_mesh("_Slot_USBC", (hw, spec.USBC_Y, spec.FLOOR + 0.011), (spec.WALL * 3.0, 0.013, 0.009)), "DIFFERENCE", col)
    _apply_bool(base, _box_mesh("_Slot_SDCard", (hw, spec.SD_SLOT_Y, spec.FLOOR + 0.0095), (spec.WALL * 3.0, 0.016, 0.0045)), "DIFFERENCE", col)
    for idx, vy in enumerate(spec.VENT_YS):
        _apply_bool(base, _box_mesh(f"_Vent_{idx}", (hw, vy, spec.FLOOR + 0.021), (spec.WALL * 3.0, 0.0028, 0.016)), "DIFFERENCE", col)

    from .strain_relief import add_base_strain_relief
    add_base_strain_relief(base, col)
    base.data.materials.clear()
    base.data.materials.append(mat)
    return base
