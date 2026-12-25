# Bolt-on left-wall 4-probe holster + figure-8 cable wrap caddy (100% support-free).
import math
import bpy
import bmesh
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

HOLSTER_YS = (0.0580, -0.0580)
HOLSTER_Z_SCREW = 0.0560
HOLSTER_Z0 = 0.0120

def _wedge_support(name, x_wall, x_in, cy, w_y, z_top, h_z):
    # Create a 45-deg self-supporting triangular prism gusset under an inner wall boss.
    bm = bmesh.new()
    y0, y1 = cy - w_y * 0.5, cy + w_y * 0.5
    z0, z1 = z_top - h_z, z_top
    v = [
        bm.verts.new((x_wall, y0, z0)), bm.verts.new((x_wall, y0, z1)), bm.verts.new((x_in, y0, z1)),
        bm.verts.new((x_wall, y1, z0)), bm.verts.new((x_wall, y1, z1)), bm.verts.new((x_in, y1, z1)),
    ]
    bm.faces.new((v[0], v[1], v[2]))
    bm.faces.new((v[3], v[5], v[4]))
    bm.faces.new((v[0], v[3], v[4], v[1]))
    bm.faces.new((v[1], v[4], v[5], v[2]))
    bm.faces.new((v[0], v[2], v[5], v[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)

def add_left_wall_holster_bosses(base, col):
    # Add 2 self-supporting M5.5x1.5 threaded bosses inside the -X left wall (above breadboard gap).
    from .screws_mesh import cut_threaded_hole_axis
    x_out = -spec.OUTER_W * 0.5
    x_wall = x_out + spec.WALL
    x_in = x_wall + 0.0045
    for idx, hy in enumerate(HOLSTER_YS):
        _apply_bool(base, _box_mesh(f"_HBoss_{idx}", ((x_wall + x_in) * 0.5 - 0.0003, hy, HOLSTER_Z_SCREW), (0.0051, 0.0114, 0.0114)), "UNION", col)
        _apply_bool(base, _wedge_support(f"_HGusset_{idx}", x_wall - 0.0005, x_in, hy, 0.0114, HOLSTER_Z_SCREW - 0.0056, 0.0050), "UNION", col)
        cut_threaded_hole_axis(base, col, f"_HThr_{idx}", (x_out - 0.0015, hy, HOLSTER_Z_SCREW), (x_in - 0.0006, hy, HOLSTER_Z_SCREW))

def create_probe_holster_caddy(col, mat):
    # Build bolt-on left-wall caddy with pH tube, DS18B20 tube, Moisture slot, NPK 3-prong guard, and cable cleats.
    x_out = -spec.OUTER_W * 0.5
    z0, body_h, plate_h = HOLSTER_Z0, 0.0520, 0.0600
    caddy = _box_mesh("Probe_Holster_Caddy", (x_out - 0.00225, 0.0, z0 + plate_h * 0.5), (0.0045, 0.1480, plate_h))
    col.objects.link(caddy)

    # Central vertical probe holster block (y = -50 to +50 mm, x = -94.5 to -115.5 mm, z = 12 to 64 mm).
    _apply_bool(caddy, _box_mesh("_HolsterBlock", (x_out - 0.0150, 0.0, z0 + body_h * 0.5), (0.0220, 0.1000, body_h)), "UNION", col)

    # Top and bottom figure-8 cable-wrap cleats resting on z0 (100% support-free when printed upright).
    cleat_h = 0.0300
    for tag, sgn in (("Top", 1.0), ("Bot", -1.0)):
        _apply_bool(caddy, _box_mesh("_CleatNeck_" + tag, (x_out - 0.0135, sgn * 0.0630, z0 + cleat_h * 0.5), (0.0190, 0.0100, cleat_h)), "UNION", col)
        _apply_bool(caddy, _box_mesh("_CleatLip_" + tag, (x_out - 0.0235, sgn * 0.0680, z0 + cleat_h * 0.5), (0.0050, 0.0200, cleat_h)), "UNION", col)

    # Cut 4 vertical top-loading probe pockets (3.5 mm solid bottom floor, zero overhangs).
    xc = x_out - 0.0150
    z_cut = z0 + 0.0035 + 0.0300
    _apply_bool(caddy, _cyl_mesh("_Pocket_PH", (xc, 0.0380, z_cut), 0.00825, 0.0600, 32), "DIFFERENCE", col)
    _apply_bool(caddy, _cyl_mesh("_Pocket_Temp", (xc, 0.0210, z_cut), 0.00430, 0.0600, 24), "DIFFERENCE", col)
    _apply_bool(caddy, _box_mesh("_Pocket_Moist", (xc, -0.0020, z_cut), (0.0052, 0.0320, 0.0600)), "DIFFERENCE", col)
    for idx, ny in enumerate((-0.0230, -0.0340, -0.0450)):
        _apply_bool(caddy, _cyl_mesh(f"_Pocket_NPK_{idx}", (xc, ny, z_cut), 0.00225, 0.0600, 20), "DIFFERENCE", col)

    # Two horizontal 6.0 mm clearance holes for bolting straight into the -X wall bosses.
    for idx, hy in enumerate(HOLSTER_YS):
        cyl = _cyl_mesh(f"_HMount_{idx}", (0.0, 0.0, 0.0), spec.LID_HOLE_R, 0.0120, 28)
        cyl.rotation_euler = (0.0, math.pi * 0.5, 0.0)
        cyl.location = (x_out - 0.00225, hy, HOLSTER_Z_SCREW)
        _apply_bool(caddy, cyl, "DIFFERENCE", col)

    caddy.data.materials.clear()
    caddy.data.materials.append(mat)
    return caddy

def create_holster_screws(col, mat):
    # Build 2 horizontal M5.5x1.5 PH2 mounting screws bolting the holster caddy onto the -X wall.
    from .screws_mesh import _build_single_screw
    x_head = -spec.OUTER_W * 0.5 - 0.0045
    out = []
    for idx, hy in enumerate(HOLSTER_YS):
        sc = _build_single_screw(f"Screw_Holster_{idx + 1}", x_head, hy, HOLSTER_Z_SCREW, 0.0120, 0.0043, 0.0036, col, mat)
        sc.rotation_euler = (0.0, -math.pi * 0.5, 0.0)
        out.append(sc)
    return out
