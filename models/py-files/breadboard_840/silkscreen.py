# Crisp vector silkscreen markings for the 840-pin breadboard top face.
import math
import os
import bpy
import bmesh
from . import spec

Z_INK = spec.BODY_TOP + 0.00008

def _load_font():
    # Load Arial Bold on Windows or fall back to Blender built-in font.
    path = r"C:\Windows\Fonts\arialbd.ttf"
    if os.path.exists(path):
        return bpy.data.fonts.load(path, check_existing=True)
    return bpy.data.fonts.get("Bfont")

def _add_rect(bm, x0, y0, x1, y1, z):
    v = [
        bm.verts.new((x0, y0, z)),
        bm.verts.new((x1, y0, z)),
        bm.verts.new((x1, y1, z)),
        bm.verts.new((x0, y1, z)),
    ]
    bm.faces.new(v)

def _add_plus(bm, cx, cy, z, arm=0.00105, thick=0.00038):
    ht = thick * 0.5
    _add_rect(bm, cx - arm, cy - ht, cx + arm, cy + ht, z)
    _add_rect(bm, cx - ht, cy - arm, cx + ht, cy + arm, z)

def _add_minus(bm, cx, cy, z, arm=0.00105, thick=0.00038):
    ht = thick * 0.5
    _add_rect(bm, cx - ht, cy - arm, cx + ht, cy + arm, z)

def _mesh_from_bm(name, bm, collection, mat):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    collection.objects.link(obj)
    return obj

def _build_rail_lines_and_signs(collection, mats):
    # Build split red/blue power rail lines and corner +/- polarity markers.
    bm_red = bmesh.new()
    bm_blue = bmesh.new()
    hlw = 0.00034
    lx0, lx1 = spec.col_x(spec.RAIL_LEFT_GROUPS[0][0]) - 0.0012, spec.col_x(spec.RAIL_LEFT_GROUPS[-1][1]) + 0.0012
    rx0, rx1 = spec.col_x(spec.RAIL_RIGHT_GROUPS[0][0]) - 0.0012, spec.col_x(spec.RAIL_RIGHT_GROUPS[-1][1]) + 0.0012

    for x0, x1 in ((lx0, lx1), (rx0, rx1)):
        _add_rect(bm_red, x0, 0.02545 - hlw, x1, 0.02545 + hlw, Z_INK)
        _add_rect(bm_blue, x0, 0.01935 - hlw, x1, 0.01935 + hlw, Z_INK)
        _add_rect(bm_red, x0, -0.01935 - hlw, x1, -0.01935 + hlw, Z_INK)
        _add_rect(bm_blue, x0, -0.02545 - hlw, x1, -0.02545 + hlw, Z_INK)

    for sx in (spec.col_x(0) - 0.0032, spec.col_x(spec.COLS - 1) + 0.0032):
        _add_plus(bm_red, sx, spec.RAIL_OUTER_Y, Z_INK)
        _add_minus(bm_blue, sx, spec.RAIL_INNER_Y, Z_INK)
        _add_plus(bm_red, sx, -spec.RAIL_INNER_Y, Z_INK)
        _add_minus(bm_blue, sx, -spec.RAIL_OUTER_Y, Z_INK)

    return (
        _mesh_from_bm("Silkscreen_Red", bm_red, collection, mats["ink_red"]),
        _mesh_from_bm("Silkscreen_Blue", bm_blue, collection, mats["ink_blue"]),
    )

def _spawn_text(text, x, y, size, rot_z, font, collection):
    curve = bpy.data.curves.new(name="_lbl_" + text, type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.resolution_u = 3
    if font:
        curve.font = font
    obj = bpy.data.objects.new("_lbl_" + text, curve)
    obj.location = (x, y, Z_INK)
    obj.rotation_euler = (0.0, 0.0, rot_z)
    collection.objects.link(obj)
    return obj

def _merge_text_objs(name, objs, mat):
    # Convert font objects to mesh and join into one clean silkscreen object.
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.convert(target="MESH")
    if len(objs) > 1:
        bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    merged.name = name
    merged.data.name = name + "_Mesh"
    merged.data.materials.clear()
    merged.data.materials.append(mat)
    merged.select_set(False)
    return merged

def create_silkscreen(collection, mats):
    # Build upright labels for the vertically oriented board (+90 deg root rotation: 1 at top, 64 at bottom).
    red_obj, blue_obj = _build_rail_lines_and_signs(collection, mats)
    font = _load_font()
    upright = -math.pi * 0.5

    # Horizontal J-A column letters across top and bottom (LEFT: J-F, RIGHT: E-A).
    top_x = spec.col_x(spec.COLS - 1) + 0.00255
    bot_x = spec.col_x(0) - 0.00255
    rows_order = spec.TOP_ROWS + spec.BOT_ROWS
    letter_objs = []
    for pos_row, label in zip(rows_order, reversed(rows_order)):
        y = spec.TERMINAL_Y[pos_row]
        letter_objs.append(_spawn_text(label, top_x, y, 0.00205, upright, font, collection))
        letter_objs.append(_spawn_text(label, bot_x, y, 0.00205, upright, font, collection))
    letters_obj = _merge_text_objs("Silkscreen_Row_Letters", letter_objs, mats["ink_black"])

    # Row numbers 1 (top) to 64 (bottom) upright along both left (+Y local) and right (-Y local) sides.
    num_objs = []
    for c in range(spec.COLS):
        label = str(spec.COLS - c)
        cx = spec.col_x(c)
        num_objs.append(_spawn_text(label, cx, 0.01640, 0.00148, upright, font, collection))
        num_objs.append(_spawn_text(label, cx, -0.01640, 0.00148, upright, font, collection))
    nums_obj = _merge_text_objs("Silkscreen_Pin_Numbers", num_objs, mats["ink_black"])

    # LEFT (A-E) and RIGHT (F-J) labels vertically in rail mid-gaps and horizontally on both ends.
    lr_objs = []
    y_left = spec.TERMINAL_Y["C"]
    y_right = spec.TERMINAL_Y["H"]
    for sx in (spec.col_x(spec.COLS - 1) + 0.00525, spec.col_x(0) - 0.00525):
        lr_objs.append(_spawn_text("LEFT", sx, y_left, 0.00205, upright, font, collection))
        lr_objs.append(_spawn_text("RIGHT", sx, y_right, 0.00205, upright, font, collection))
    rail_mid_y = (spec.RAIL_INNER_Y + spec.RAIL_OUTER_Y) * 0.5
    lr_objs.append(_spawn_text("LEFT", 0.0, rail_mid_y, 0.00235, 0.0, font, collection))
    lr_objs.append(_spawn_text("RIGHT", 0.0, -rail_mid_y, 0.00235, math.pi, font, collection))
    lr_obj = _merge_text_objs("Silkscreen_Left_Right", lr_objs, mats["ink_black"])

    return (red_obj, blue_obj, letters_obj, nums_obj, lr_obj)
