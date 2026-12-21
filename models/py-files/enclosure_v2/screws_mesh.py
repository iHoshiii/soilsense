# 3D-printable coarse-pitch M5.5x1.5 helical screws and matching internal screw-track cutters.
import math
import bpy
import bmesh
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
    # Stitch radial vertex rings with triangulated caps and sides into a 100% manifold mesh.
    bm = bmesh.new()
    v_bot = bm.verts.new((cx, cy, z_bot))
    v_top = bm.verts.new((cx, cy, z_top))
    ring_verts = [[bm.verts.new(p) for p in ring] for ring in ring_coords]
    segs = len(ring_verts[0])

    for it in range(segs):
        jn = (it + 1) % segs
        bm.faces.new((v_bot, ring_verts[0][jn], ring_verts[0][it]))
        bm.faces.new((v_top, ring_verts[-1][it], ring_verts[-1][jn]))
    for iz in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[iz], ring_verts[iz + 1]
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
    # Parametric helical cutter solid with triangulated faces and non-coplanar angular offset.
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

def cut_threaded_hole(target, col, name, cx, cy, z_top, depth):
    # Subtract an exact coarse helical screw track (0.25 mm radial fit clearance) into target.
    cutter = make_thread_solid(
        name, cx, cy, z_top - depth, z_top + 0.0017,
        spec.HOLE_R_MIN, spec.HOLE_R_MAJ, spec.THREAD_PITCH, segs=24, ang_off=0.137,
    )
    _apply_bool(target, cutter, "DIFFERENCE", col)

def _build_single_screw(name, cx, cy, z_head_bot, shaft_len, head_r, head_h, col, mat):
    # Build shaft + flared collar + cylindrical thumb head as one single manifold mesh, then cut slot.
    segs = 24
    rings = max(14, int(round(shaft_len / 0.00025)))
    taper_z = 0.0009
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

    # Smooth transition rings into thumb head (no boolean union seam!).
    for z_h, r_h in ((0.00015, head_r), (head_h * 0.5, head_r), (head_h, head_r)):
        coords.append([(r_h * math.cos(0.137 + 2.0 * math.pi * (it / segs)), r_h * math.sin(0.137 + 2.0 * math.pi * (it / segs)), z_h) for it in range(segs)])

    screw = _mesh_from_rings(name, 0.0, 0.0, -shaft_len, head_h, coords)
    col.objects.link(screw)
    slot = _box_mesh("_Slot_" + name, (0.0, 0.0, head_h - 0.0003), (head_r * 1.65, 0.0015, 0.0022))
    _apply_bool(screw, slot, "DIFFERENCE", col)
    screw.location = (cx, cy, z_head_bot)
    screw.data.materials.clear()
    screw.data.materials.append(mat)
    return screw

def create_printable_screws(col, mat):
    # Build all 8 matching printable M5.5x1.5 thumb screws (4 lid corners + 4 cable clamp screws).
    from .strain_relief import CLAMP_YC, SADDLES
    lid_screws = []
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        z_lid_top = spec.profile_z(bx) + spec.LID_H
        s = _build_single_screw(f"Screw_Lid_{idx + 1}", bx, by, z_lid_top - 0.0006, 0.0115, 0.0043, 0.0030, col, mat)
        lid_screws.append(s)

    clamp_screws = []
    for tag, _, _, z_saddle, screw_xs, _ in SADDLES:
        z_bar_top = z_saddle + 0.0008 + 0.0054
        for idx, sx in enumerate(screw_xs):
            s = _build_single_screw(f"Screw_Clamp_{tag}_{idx + 1}", sx, CLAMP_YC, z_bar_top - 0.0006, 0.0110, 0.0039, 0.0028, col, mat)
            clamp_screws.append(s)
    return lid_screws, clamp_screws
