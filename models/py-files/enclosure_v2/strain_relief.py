# External M3 screw-down cable strain-relief saddles/clamps and internal zip-tie anchors.
import bpy
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh
from .lid_mesh import _cyl_y_mesh

# Saddle A clamps TEMP (-52 mm) & MOIST (-26 mm); Saddle B clamps NPK (+4 mm).
CLAMP_Y0 = -spec.OUTER_L * 0.5 + 0.0005
CLAMP_DEPTH = 0.0095
CLAMP_YC = -spec.OUTER_L * 0.5 - CLAMP_DEPTH * 0.5 + 0.0005

SADDLES = (
    # (tag, cx, width, z_top, screw_xs, cables: (x, zc, r, is_round))
    ("Left", -0.0390, 0.0480, 0.0138, (-0.0595, -0.0185), ((-0.052, 0.0145, 0.0020, True), (-0.026, 0.0145, 0.0011, False))),
    ("NPK", 0.0040, 0.0240, 0.0176, (-0.0045, 0.0125), ((0.004, 0.0185, 0.0023, True),)),
)

def add_base_strain_relief(base, col):
    # Add two external M3 cable-clamp saddles outside the -Y wall plus 3 internal zip-tie bridges.
    for tag, cx, w, z_top, screw_xs, cables in SADDLES:
        saddle = _box_mesh("_Saddle_" + tag, (cx, CLAMP_YC, z_top * 0.5), (w, CLAMP_DEPTH, z_top))
        _apply_bool(base, saddle, "UNION", col)
        for idx, sx in enumerate(screw_xs):
            hole = _cyl_mesh(f"_SaddleHole_{tag}_{idx}", (sx, CLAMP_YC, z_top - 0.0055), spec.BOSS_HOLE_R, 0.012)
            _apply_bool(base, hole, "DIFFERENCE", col)
        for idx, (kx, kc, kr, is_r) in enumerate(cables):
            if is_r:
                _apply_bool(base, _cyl_y_mesh(f"_SaddleGrv_{tag}_{idx}", (kx, CLAMP_YC, kc), kr, CLAMP_DEPTH * 1.4), "DIFFERENCE", col)
            else:
                _apply_bool(base, _box_mesh(f"_SaddleGrv_{tag}_{idx}", (kx, CLAMP_YC, kc), (0.0052, CLAMP_DEPTH * 1.4, kr * 2.0)), "DIFFERENCE", col)

    # Three internal zip-tie anchor bridges on the inner floor behind TEMP, MOIST, and NPK slots.
    y_anc = -spec.OUTER_L * 0.5 + spec.WALL + 0.0042
    for tag, ax in (("Temp", -0.052), ("Moist", -0.026), ("NPK", 0.004)):
        blk = _box_mesh("_ZipAnc_" + tag, (ax, y_anc, spec.FLOOR + 0.0018), (0.0090, 0.0042, 0.0044))
        _apply_bool(base, blk, "UNION", col)
        slot = _box_mesh("_ZipSlot_" + tag, (ax, y_anc, spec.FLOOR + 0.0011), (0.0046, 0.0065, 0.0022))
        _apply_bool(base, slot, "DIFFERENCE", col)

def create_cable_clamp_bars(col, mat):
    # Create the 2 removable top M3 clamp bars that bolt onto the saddles to lock 2 m cables tightly.
    bars = []
    bar_h = 0.0054
    for tag, cx, w, z_saddle, screw_xs, cables in SADDLES:
        z_bot = z_saddle + 0.0008
        bar = _box_mesh("Cable_Clamp_" + tag, (cx, CLAMP_YC, z_bot + bar_h * 0.5), (w, CLAMP_DEPTH - 0.0008, bar_h))
        col.objects.link(bar)
        for idx, sx in enumerate(screw_xs):
            _apply_bool(bar, _cyl_mesh(f"_ClampHole_{tag}_{idx}", (sx, CLAMP_YC, z_bot + bar_h * 0.5), spec.LID_HOLE_R, bar_h + 0.004), "DIFFERENCE", col)
            _apply_bool(bar, _cyl_mesh(f"_ClampCS_{tag}_{idx}", (sx, CLAMP_YC, z_bot + bar_h - 0.0008), spec.LID_CSINK_R, 0.0022), "DIFFERENCE", col)
        for idx, (kx, kc, kr, is_r) in enumerate(cables):
            if is_r:
                _apply_bool(bar, _cyl_y_mesh(f"_ClampGrv_{tag}_{idx}", (kx, CLAMP_YC, kc), kr, CLAMP_DEPTH * 1.4), "DIFFERENCE", col)
            else:
                _apply_bool(bar, _box_mesh(f"_ClampGrv_{tag}_{idx}", (kx, CLAMP_YC, kc), (0.0052, CLAMP_DEPTH * 1.4, kr * 2.0)), "DIFFERENCE", col)
        bar.data.materials.clear()
        bar.data.materials.append(mat)
        bars.append(bar)
    return bars
