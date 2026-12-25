# True hidden internal screw-down cable clamp saddles and top clamp bars inside the -Y wall.
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

CLAMP_Y = -spec.OUTER_L * 0.5 + spec.WALL + 0.0044
CLAMP_DEPTH = 0.0088
CLAMP_BAR_H = 0.0065
CLAMP_BAR_GAP = 0.0004

# Each clamp group: (name, x0, x1, z_split, screw_xs, cable_grooves[(cx, r)]).
CLAMP_GROUPS = (
    ("Left", -0.0740, -0.0240, 0.0160, (-0.0700, -0.0500, -0.0280), ((-0.0620, 0.0024), (-0.0380, 0.0030))),
    ("NPK", 0.0505, 0.0755, 0.0180, (0.0545, 0.0715), ((0.0630, 0.0035),)),
)

def _groove_cyl(name, cx, cy, zc, r, length):
    import bmesh
    import bpy
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24, radius1=r, radius2=r, depth=length)
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        v.co.x, v.co.y, v.co.z = x + cx, z + cy, -y + zc
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def add_internal_strain_relief(base, col):
    # Build solid internal lower clamp saddles with M5.5x1.5 screw tracks inside the -Y wall.
    from .screws_mesh import cut_threaded_hole
    for gname, x0, x1, z_split, screw_xs, grooves in CLAMP_GROUPS:
        cx, bw = (x0 + x1) * 0.5, x1 - x0
        bh = z_split - spec.FLOOR
        saddle = _box_mesh("_ClampBase_" + gname, (cx, CLAMP_Y, spec.FLOOR + bh * 0.5 - 0.0004), (bw, CLAMP_DEPTH + 0.0006, bh + 0.0008))
        _apply_bool(base, saddle, "UNION", col)
        for idx, (gx, gr) in enumerate(grooves):
            _apply_bool(base, _groove_cyl(f"_BaseGrv_{gname}_{idx}", gx, CLAMP_Y, z_split, gr, CLAMP_DEPTH + 0.004), "DIFFERENCE", col)
        for idx, sx in enumerate(screw_xs):
            cut_threaded_hole(base, col, f"_ClampThr_{gname}_{idx}", sx, CLAMP_Y, z_split, bh - 0.0012)

def create_internal_cable_clamps(col, mat):
    # Build the 2 removable top clamp bars that bolt straight down onto the cables inside the box.
    bars = []
    for gname, x0, x1, z_split, screw_xs, grooves in CLAMP_GROUPS:
        cx, bw = (x0 + x1) * 0.5, x1 - x0
        z_bot = z_split + CLAMP_BAR_GAP
        bar = _box_mesh("Internal_Clamp_" + gname, (cx, CLAMP_Y, z_bot + CLAMP_BAR_H * 0.5), (bw, CLAMP_DEPTH - 0.0008, CLAMP_BAR_H))
        col.objects.link(bar)
        for idx, (gx, gr) in enumerate(grooves):
            _apply_bool(bar, _groove_cyl(f"_BarGrv_{gname}_{idx}", gx, CLAMP_Y, z_split, gr, CLAMP_DEPTH + 0.004), "DIFFERENCE", col)
        for idx, sx in enumerate(screw_xs):
            _apply_bool(bar, _cyl_mesh(f"_BarHole_{gname}_{idx}", (sx, CLAMP_Y, z_bot + CLAMP_BAR_H * 0.5), spec.LID_HOLE_R, CLAMP_BAR_H + 0.004, 28), "DIFFERENCE", col)
        bar.data.materials.clear()
        bar.data.materials.append(mat)
        bars.append(bar)
    return bars

def create_cable_clamp_screws(col, mat):
    # Build 5 internal cable-clamp PH2 screws (same M5.5x1.5 pitch, 12.0 mm shaft) for TEMP, MOIST, and NPK.
    from .screws_mesh import _build_single_screw
    out = []
    for gname, _, _, z_split, screw_xs, _ in CLAMP_GROUPS:
        z_head = z_split + CLAMP_BAR_GAP + CLAMP_BAR_H
        for idx, sx in enumerate(screw_xs):
            out.append(_build_single_screw(f"Screw_Cable_{gname}_{idx + 1}", sx, CLAMP_Y, z_head, 0.0120, 0.0043, 0.0036, col, mat))
    return out
