# 3D-printable coarse-pitch M5.5x1.5 helical corner screws and matching internal screw-track cutters.
import math
import bpy
import bmesh
from mathutils import Vector
from . import spec
from .base_mesh import _apply_bool, _box_mesh

def _thread_profile(phase):
    # 45-deg trapezoidal profile with flat root and crest for clean FDM printing (0.4 mm nozzle).
    if phase < 0.15:
        return 0.0
    if phase < 0.45:
        return (phase - 0.15) / 0.30
    if phase < 0.60:
        return 1.0
    if phase < 0.90:
        return 1.0 - (phase - 0.60) / 0.30
    return 0.0

def _mesh_from_rings(name, cx, cy, z_bot, z_top, ring_coords):
    bm = bmesh.new()
    v_bot = bm.verts.new((cx, cy, z_bot))
    v_top = bm.verts.new((cx, cy, z_top))
    rv = [[bm.verts.new(p) for p in ring] for ring in ring_coords]
    segs = len(rv[0])
    for it in range(segs):
        jn = (it + 1) % segs
        bm.faces.new((v_bot, rv[0][jn], rv[0][it]))
        bm.faces.new((v_top, rv[-1][it], rv[-1][jn]))
    for iz in range(len(rv) - 1):
        r0, r1 = rv[iz], rv[iz + 1]
        for it in range(segs):
            jn = (it + 1) % segs
            bm.faces.new((r0[it], r0[jn], r1[jn]))
            bm.faces.new((r0[it], r1[jn], r1[it]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def make_thread_solid(name, cx, cy, z_bot, z_top, r_min, r_maj, pitch=0.0015, segs=24, ang_off=0.137):
    h = z_top - z_bot
    rings = max(14, int(round(h / 0.00025)))
    taper_z = 0.0009
    coords = []
    for iz in range(rings + 1):
        z = z_bot + h * (iz / rings)
        taper = min(1.0, max(0.0, (z - z_bot) / taper_z), max(0.0, (z_top - z) / taper_z))
        row = []
        for it in range(segs):
            th = ang_off + 2.0 * math.pi * (it / segs)
            phase = ((z / pitch) - (th / (2.0 * math.pi))) % 1.0
            r = r_min + (r_maj - r_min) * _thread_profile(phase) * taper
            row.append((cx + r * math.cos(th), cy + r * math.sin(th), z))
        coords.append(row)
    return _mesh_from_rings(name, cx, cy, z_bot, z_top, coords)

def cut_threaded_hole_axis(target, col, name, p_start, p_end, r_min=None, r_maj=None, pitch=None):
    # Subtract a shop-safe helical track oriented along any axis from p_start to p_end.
    v0, v1 = Vector(p_start), Vector(p_end)
    vec = v1 - v0
    cutter = make_thread_solid(
        name, 0.0, 0.0, 0.0, vec.length,
        spec.HOLE_R_MIN if r_min is None else r_min,
        spec.HOLE_R_MAJ if r_maj is None else r_maj,
        spec.THREAD_PITCH if pitch is None else pitch,
        segs=24, ang_off=0.137,
    )
    cutter.rotation_euler = vec.normalized().to_track_quat("Z", "Y").to_euler()
    cutter.location = p_start
    _apply_bool(target, cutter, "DIFFERENCE", col)

def cut_threaded_hole(target, col, name, cx, cy, z_top, depth):
    # Subtract an exact coarse helical screw track (0.35 mm radial shop-safe clearance) into target.
    cut_threaded_hole_axis(target, col, name, (cx, cy, z_top - depth), (cx, cy, z_top + 0.0017))

def _phillips_cutter(name, z_top, r_top=0.0030, depth=0.0026):
    # Build a true tapered ISO 4757 PH2 cruciform cone cutter (12-vertex star tapering to a point).
    def _star(r, w, c, z):
        pts = ((r, -w), (r, w), (c, c), (w, r), (-w, r), (-c, c), (-r, w), (-r, -w), (-c, -c), (-w, -r), (w, -r), (c, -c))
        return [(x, y, z) for x, y in pts]
    rings = (
        _star(r_top * 0.18, r_top * 0.075, r_top * 0.10, z_top - depth + 0.00025),
        _star(r_top, r_top * 0.26, r_top * 0.37, z_top),
        _star(r_top * 1.12, r_top * 0.29, r_top * 0.41, z_top + 0.0005),
    )
    return _mesh_from_rings(name, 0.0, 0.0, z_top - depth, z_top + 0.0005, rings)

def _build_single_screw(name, cx, cy, z_head_bot, shaft_len, head_r, head_h, col, mat):
    segs, rings, taper_z = 24, max(14, int(round(shaft_len / 0.00025))), 0.0009
    coords = []
    for iz in range(rings + 1):
        z = -shaft_len + shaft_len * (iz / rings)
        taper = min(1.0, max(0.0, (z + shaft_len) / taper_z), max(0.0, (-z) / taper_z))
        row = []
        for it in range(segs):
            th = 0.137 + 2.0 * math.pi * (it / segs)
            phase = ((z / spec.THREAD_PITCH) - (th / (2.0 * math.pi))) % 1.0
            r = spec.SCREW_R_MIN + (spec.SCREW_R_MAJ - spec.SCREW_R_MIN) * _thread_profile(phase) * taper
            row.append((r * math.cos(th), r * math.sin(th), z))
        coords.append(row)
    for z_h, r_h in ((0.00015, head_r), (head_h * 0.72, head_r), (head_h, head_r * 0.90)):
        coords.append([(r_h * math.cos(0.137 + 2.0 * math.pi * (it / segs)), r_h * math.sin(0.137 + 2.0 * math.pi * (it / segs)), z_h) for it in range(segs)])
    screw = _mesh_from_rings(name, 0.0, 0.0, -shaft_len, head_h, coords)
    col.objects.link(screw)
    _apply_bool(screw, _phillips_cutter("_PH2_" + name, head_h, r_top=0.0030, depth=0.0026), "DIFFERENCE", col)
    screw.location = (cx, cy, z_head_bot)
    screw.data.materials.clear()
    screw.data.materials.append(mat)
    return screw

def create_printable_screws(col, mat):
    # Build 4 corner lid screws + 4 underside solar-rail screws + 2 side solar panel-lock PH2 screws.
    from .lid_mesh import _solar_rail_specs
    out = [
        _build_single_screw(f"Screw_Lid_{idx + 1}", bx, by, spec.TOTAL_H - 0.0006, 0.0120, 0.0043, 0.0036, col, mat)
        for idx, (bx, by) in enumerate(spec.BOSS_XY)
    ]
    dy = spec.SOLAR_RAIL_PEG_DY
    z_clamp = spec.TOTAL_H + spec.SOLAR_ELEV + 0.0017
    clamp_y = {"TR": 0.0540, "BR": -0.0540}
    for tag, ix, wx, px, cy in _solar_rail_specs():
        rs = _build_single_screw("Screw_Rail_" + tag, px, cy - dy, spec.BASE_H, 0.0120, 0.0043, 0.0036, col, mat)
        rs.rotation_euler = (math.pi, 0.0, 0.0)
        out.append(rs)
        if tag in clamp_y:
            x_head = wx - ix * (0.0045 * 0.5 + 0.0044)
            cs = _build_single_screw("Screw_Clamp_" + tag, x_head, clamp_y[tag], z_clamp, 0.0105, 0.0048, 0.0036, col, mat)
            cs.rotation_euler = (0.0, -ix * math.pi * 0.5, 0.0)
            out.append(cs)
    px, py = spec.OLED_PCB_XY
    for tag, by in (("R", py - 0.0215), ("L", py + 0.0215)):
        oscr = _build_single_screw("Screw_OLED_" + tag, px - 0.0020, by, spec.BASE_H - 0.0092, 0.0085, 0.0043, 0.0036, col, mat)
        oscr.rotation_euler = (math.pi, 0.0, 0.0)
        out.append(oscr)
    return out

def export_accessories_flat(door, locks, clamps, oled_clamp, path, export_fn):
    # Lay OLED door + OLED back clamp + 2 internal cable clamp bars + 4 solar rails on Z=0 (support-free).
    items = [door, *locks, *clamps, oled_clamp]
    saved = [(o, o.location.copy(), o.rotation_euler.copy()) for o in items]
    targets = [(door, (0.0, 0.0, 0.0), 0.0, 0.0)]
    for i, lk in enumerate(locks):
        targets.append((lk, (math.pi * 0.5, 0.0, 0.0), 0.046 + i * 0.028, 0.0))
    for i, cb in enumerate(clamps):
        targets.append((cb, (math.pi, 0.0, 0.0), i * 0.058, 0.036))
    targets.append((oled_clamp, (0.0, 0.0, 0.0), 0.120, 0.036))
    for obj, rot, tx, ty in targets:
        obj.rotation_euler, obj.location = rot, (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        obj.location = (tx - min(v.x for v in bb), ty - min(v.y for v in bb), -min(v.z for v in bb))
    bpy.context.view_layer.update()
    export_fn(items, path)
    for o, loc, rot in saved:
        o.location, o.rotation_euler = loc, rot
    bpy.context.view_layer.update()
