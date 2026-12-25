# Integrated one-piece left-wall 4-probe holster + figure-8 cable wrap (measured probe tips, Z=0 support-free).
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

def add_integrated_probe_holster(base, col):
    # Fuse the 4-probe holster block (64 mm deep pockets) and 2 cable cleats onto the -X wall from Z=0.
    x_out = -spec.OUTER_W * 0.5
    body_w = 0.0250
    body_l = 0.1140
    body_h = 0.0680
    cleat_h = 0.0360

    # Central vertical probe holster block (x = -115.0 to -89.2 mm, y = -57 to +57 mm, z = 0 to 68 mm).
    _apply_bool(base, _box_mesh("_HolsterBlock", (x_out - body_w * 0.5 + 0.0004, 0.0, body_h * 0.5), (body_w + 0.0008, body_l, body_h)), "UNION", col)

    # Top and bottom figure-8 cable-wrap cleats resting flat on Z=0 (100% support-free, zero overhangs).
    for tag, sgn in (("Top", 1.0), ("Bot", -1.0)):
        _apply_bool(base, _box_mesh("_CleatNeck_" + tag, (x_out - 0.0105, sgn * 0.0700, cleat_h * 0.5), (0.0220, 0.0100, cleat_h)), "UNION", col)
        _apply_bool(base, _box_mesh("_CleatLip_" + tag, (x_out - 0.0225, sgn * 0.0760, cleat_h * 0.5), (0.0050, 0.0220, cleat_h)), "UNION", col)

    # Cut 4 measured vertical top-loading probe pockets (4.0 mm solid floor -> 64.0 mm deep).
    xc = x_out - body_w * 0.5
    z_deep = 0.0040 + 0.0400
    # 1. pH electrode + cap (20.0 mm OD bore, 64 mm deep, holds 125 mm probe upright).
    _apply_bool(base, _cyl_mesh("_Pocket_PH", (xc, 0.0435, z_deep), 0.0100, 0.0800, 32), "DIFFERENCE", col)
    # 2. DS18B20 temp tip (13.5 mm OD bore for 2-2.5x wire wrap, 44 mm deep for 35 mm steel tip).
    _apply_bool(base, _cyl_mesh("_Pocket_Temp", (xc, 0.0230, 0.0240 + 0.0300), 0.00675, 0.0600, 28), "DIFFERENCE", col)
    # 3. Moisture blade (27.0 x 6.5 mm slot for 24 mm blade width, 64 mm deep).
    _apply_bool(base, _box_mesh("_Pocket_Moist", (xc, -0.0010, z_deep), (0.0065, 0.0270, 0.0800)), "DIFFERENCE", col)
    # 4. NPK 3-prong guard (64 mm deep, 3 equal-spaced 8.0 mm OD round bores at 12.5 mm pitch for +/-2.5 mm margin).
    for idx, ny in enumerate((-0.0245, -0.0370, -0.0495)):
        _apply_bool(base, _cyl_mesh(f"_Pocket_NPK_{idx}", (xc, ny, z_deep), 0.0040, 0.0800, 24), "DIFFERENCE", col)
