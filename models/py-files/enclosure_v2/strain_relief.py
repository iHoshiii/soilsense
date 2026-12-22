# Hidden internal cable strain relief: S-bend grip posts and floor zip-tie anchors inside the -Y wall.
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

def add_internal_strain_relief(base, col):
    # Completely hidden inside the bottom wire bay so the outer enclosure stays 100% smooth and sleek.
    y_inner = -spec.OUTER_L * 0.5 + spec.WALL
    y_anc = y_inner + 0.0045
    post_h = 0.0170
    post_z = spec.FLOOR + post_h * 0.5 - 0.0004

    for tag, cx in (("Temp", -0.0600), ("Moist", -0.0340), ("NPK", -0.0020)):
        # Floor zip-tie bridge loop right inside each probe port (cinch a 2.5 mm cable tie around jacket).
        blk = _box_mesh("_ZipAnc_" + tag, (cx, y_anc, spec.FLOOR + 0.0022), (0.0096, 0.0044, 0.0052))
        _apply_bool(base, blk, "UNION", col)
        slot = _box_mesh("_ZipSlot_" + tag, (cx, y_anc, spec.FLOOR + 0.0013), (0.0050, 0.0068, 0.0024))
        _apply_bool(base, slot, "DIFFERENCE", col)

        # Pair of staggered internal S-bend strain-relief posts to trap 2 m cable pulls inside the shell.
        for side, dx, dy in (("L", -0.0062, 0.0036), ("R", 0.0062, 0.0080)):
            post = _cyl_mesh(f"_GripPost_{tag}_{side}", (cx + dx, y_inner + dy, post_z), 0.0019, post_h + 0.0008, 20)
            _apply_bool(base, post, "UNION", col)
