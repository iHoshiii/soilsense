# Procedural bmesh generator for the 840-hole breadboard housing.
import bpy
import bmesh
from . import spec

def _build_grid_axes():
    # Build sorted X and Y breakpoints plus lookup maps for hole cells.
    ch = spec.HOLE_CHAMFER * 0.5
    xs = [-spec.LENGTH * 0.5]
    x_cell = {}
    for c in range(spec.COLS):
        cx = spec.col_x(c)
        x_cell[c] = len(xs)
        xs.extend((cx - ch, cx + ch))
    xs.append(spec.LENGTH * 0.5)

    # Order Y breakpoints strictly ascending from -WIDTH/2 to +WIDTH/2.
    y_features = (
        [("rail", spec.RAIL_Y[0]), ("rail", spec.RAIL_Y[1]), ("seam", -spec.SEAM_Y)]
        + [("term", spec.TERMINAL_Y[r]) for r in reversed(spec.BOT_ROWS)]
        + [("trough", 0.0)]
        + [("term", spec.TERMINAL_Y[r]) for r in reversed(spec.TOP_ROWS)]
        + [("seam", spec.SEAM_Y), ("rail", spec.RAIL_Y[2]), ("rail", spec.RAIL_Y[3])]
    )
    ys = [-spec.WIDTH * 0.5]
    hole_y_cells = {}
    trough_indices = set()
    seam_indices = set()
    for kind, yc in y_features:
        if kind in ("rail", "term"):
            hole_y_cells[(kind, yc)] = len(ys)
            ys.extend((yc - ch, yc + ch))
        elif kind == "seam":
            seam_indices.add(len(ys))
            ys.extend((yc - spec.SEAM_HALF, yc + spec.SEAM_HALF))
        elif kind == "trough":
            trough_indices.update((len(ys) + 1, len(ys) + 2))
            ys.extend((-spec.TROUGH_OUTER, -spec.TROUGH_INNER, spec.TROUGH_INNER, spec.TROUGH_OUTER))
    ys.append(spec.WIDTH * 0.5)
    return xs, ys, x_cell, hole_y_cells, trough_indices, seam_indices

def _add_hole_pocket(bm, v_ring, cx, cy, z_top):
    # Create a 45-degree chamfered lip, recessed shaft, and bottom clip cap.
    hi = spec.HOLE_INNER * 0.5
    z_cham = z_top - spec.CHAMFER_DROP
    z_bot = z_top - spec.HOLE_DEPTH
    mid = [
        bm.verts.new((cx - hi, cy - hi, z_cham)),
        bm.verts.new((cx + hi, cy - hi, z_cham)),
        bm.verts.new((cx + hi, cy + hi, z_cham)),
        bm.verts.new((cx - hi, cy + hi, z_cham)),
    ]
    bot = [
        bm.verts.new((cx - hi, cy - hi, z_bot)),
        bm.verts.new((cx + hi, cy - hi, z_bot)),
        bm.verts.new((cx + hi, cy + hi, z_bot)),
        bm.verts.new((cx - hi, cy + hi, z_bot)),
    ]
    for i in range(4):
        j = (i + 1) % 4
        f_cham = bm.faces.new((v_ring[i], v_ring[j], mid[j], mid[i]))
        f_cham.material_index = 0
        f_wall = bm.faces.new((mid[i], mid[j], bot[j], bot[i]))
        f_wall.material_index = 1
    f_cap = bm.faces.new((bot[0], bot[1], bot[2], bot[3]))
    f_cap.material_index = 2

def _add_side_and_bottom(bm, grid, nx, ny, z_bot):
    # Close the outer perimeter walls down to z_bot and cap the underside.
    ring_top = (
        [grid[0][ix] for ix in range(nx - 1)]
        + [grid[iy][nx - 1] for iy in range(ny - 1)]
        + [grid[ny - 1][ix] for ix in range(nx - 1, 0, -1)]
        + [grid[iy][0] for iy in range(ny - 1, 0, -1)]
    )
    ring_bot = [bm.verts.new((v.co.x, v.co.y, z_bot)) for v in ring_top]
    n = len(ring_top)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((ring_top[j], ring_top[i], ring_bot[i], ring_bot[j]))
        f.material_index = 0
    f_bot = bm.faces.new(list(reversed(ring_bot)))
    f_bot.material_index = 0

def create_body_object(collection, mats):
    # Build and link the main 840-hole breadboard housing mesh object.
    xs, ys, x_cell, hole_y_cells, trough_idx, seam_idx = _build_grid_axes()
    nx, ny = len(xs), len(ys)
    bm = bmesh.new()
    grid = []
    for iy, y in enumerate(ys):
        z = spec.BODY_TOP - (spec.TROUGH_DEPTH if iy in trough_idx else 0.0)
        grid.append([bm.verts.new((x, y, z)) for x in xs])

    # Map every (ix, iy) cell that should become one of the 840 tie-point holes.
    hole_cells = {}
    for yc in spec.TERMINAL_Y.values():
        iy = hole_y_cells[("term", yc)]
        for c in range(spec.COLS):
            hole_cells[(x_cell[c], iy)] = (spec.col_x(c), yc)
    rcols = spec.rail_col_indices()
    for yc in spec.RAIL_Y:
        iy = hole_y_cells[("rail", yc)]
        for c in rcols:
            hole_cells[(x_cell[c], iy)] = (spec.col_x(c), yc)
    assert len(hole_cells) == spec.COLS * 10 + 200

    # Populate top surface faces, recessed seams, and all 840 hole pockets.
    for iy in range(ny - 1):
        for ix in range(nx - 1):
            ring = (grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix])
            if (ix, iy) in hole_cells:
                cx, cy = hole_cells[(ix, iy)]
                _add_hole_pocket(bm, ring, cx, cy, spec.BODY_TOP)
            elif iy in seam_idx:
                z_s = spec.BODY_TOP - spec.SEAM_DEPTH
                s_verts = [bm.verts.new((v.co.x, v.co.y, z_s)) for v in ring]
                bm.faces.new((ring[0], ring[1], s_verts[1], s_verts[0])).material_index = 3
                bm.faces.new((ring[2], ring[3], s_verts[3], s_verts[2])).material_index = 3
                bm.faces.new(s_verts).material_index = 3
                if ix == 0:
                    bm.faces.new((ring[3], ring[0], s_verts[0], s_verts[3])).material_index = 3
                if ix == nx - 2:
                    bm.faces.new((ring[1], ring[2], s_verts[2], s_verts[1])).material_index = 3
            else:
                mat_idx = 3 if (iy in trough_idx or (iy + 1) in trough_idx) else 0
                bm.faces.new(ring).material_index = mat_idx

    _add_side_and_bottom(bm, grid, nx, ny, spec.BODY_BOTTOM)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Breadboard_840_Body_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Breadboard_Body", mesh)
    obj.data.materials.append(mats["body"])
    obj.data.materials.append(mats["hole_wall"])
    obj.data.materials.append(mats["metal_clip"])
    obj.data.materials.append(mats["groove"])
    collection.objects.link(obj)
    return obj
