# Wire geometry, DuPont connectors, pin lookup, and wire materials.
import bpy
import bmesh
from mathutils import Vector
from . import spec
from .materials import _make_pbr

ROWS_ORDER = spec.TOP_ROWS + spec.BOT_ROWS
LETTER_TO_POS = dict(zip(reversed(ROWS_ORDER), ROWS_ORDER))

def hole_xy(letter, row_num):
    # Return world (x, y) in meters for a pin on the vertically rotated breadboard (J-F left, E-A right, 1 top).
    pos_row = LETTER_TO_POS[letter.upper()]
    y_loc = spec.TERMINAL_Y[pos_row]
    x_loc = spec.col_x(spec.COLS - row_num)
    return (-y_loc, x_loc)

def build_wire_materials():
    # Create PBR and Workbench viewport colors for wires, modules, and metal hardware.
    return {
        "red": _make_pbr("Wire_Red", (0.72, 0.04, 0.04), roughness=0.4, vp_color=(0.86, 0.14, 0.14)),
        "black": _make_pbr("Wire_Black", (0.04, 0.04, 0.045), roughness=0.45, vp_color=(0.12, 0.12, 0.14)),
        "blue": _make_pbr("Wire_Blue", (0.03, 0.18, 0.72), roughness=0.4, vp_color=(0.14, 0.42, 0.90)),
        "green": _make_pbr("Wire_Green", (0.03, 0.46, 0.12), roughness=0.4, vp_color=(0.14, 0.72, 0.28)),
        "white": _make_pbr("Wire_White", (0.86, 0.86, 0.84), roughness=0.4, vp_color=(0.82, 0.86, 0.92)),
        "yellow": _make_pbr("Wire_Yellow", (0.82, 0.62, 0.02), roughness=0.4, vp_color=(0.96, 0.82, 0.14)),
        "brown": _make_pbr("Wire_Brown", (0.28, 0.11, 0.04), roughness=0.45, vp_color=(0.50, 0.27, 0.13)),
        "gray": _make_pbr("Wire_Gray", (0.34, 0.36, 0.38), roughness=0.45, vp_color=(0.56, 0.58, 0.62)),
        "violet": _make_pbr("Wire_Violet", (0.38, 0.08, 0.66), roughness=0.4, vp_color=(0.56, 0.24, 0.86)),
        "orange": _make_pbr("Wire_Orange", (0.86, 0.34, 0.02), roughness=0.4, vp_color=(0.96, 0.50, 0.10)),
        "btn_blue": _make_pbr("Button_Blue_Cap", (0.04, 0.26, 0.78), roughness=0.35, vp_color=(0.14, 0.44, 0.94)),
        "conn_white": _make_pbr("Connector_White_Nylon", (0.88, 0.88, 0.86), roughness=0.35, vp_color=(0.95, 0.95, 0.93)),
        "cell_red": _make_pbr("Battery_18650_Red", (0.64, 0.04, 0.05), roughness=0.30, vp_color=(0.82, 0.14, 0.14)),
        "res_blue": _make_pbr("Resistor_MetalFilm", (0.14, 0.48, 0.72), roughness=0.32, vp_color=(0.30, 0.68, 0.90)),
        "gold": _make_pbr("Moisture_Gold_Pad", (0.76, 0.58, 0.14), roughness=0.28, metallic=0.88, vp_color=(0.88, 0.72, 0.24)),
        "oled_glass": _make_pbr("OLED_Screen_Glass", (0.015, 0.02, 0.025), roughness=0.12, coat=0.4, vp_color=(0.03, 0.04, 0.05)),
        "oled_cyan": _make_pbr("OLED_Pixel_Cyan", (0.08, 0.78, 0.92), roughness=0.2, vp_color=(0.24, 0.88, 0.98)),
        "dupont": _make_pbr("DuPont_Housing", (0.03, 0.03, 0.035), roughness=0.5, vp_color=(0.08, 0.08, 0.10)),
        "metal": _make_pbr("Pin_Metal", (0.68, 0.70, 0.72), roughness=0.25, metallic=0.95, vp_color=(0.76, 0.78, 0.82)),
        "brass": _make_pbr("Screw_Brass", (0.72, 0.56, 0.18), roughness=0.3, metallic=0.9, vp_color=(0.86, 0.72, 0.30)),
        "pcb_red": _make_pbr("TTL_PCB_Red", (0.58, 0.03, 0.04), roughness=0.35, vp_color=(0.74, 0.11, 0.13)),
        "pcb_blue": _make_pbr("PM_PCB_Blue", (0.02, 0.14, 0.44), roughness=0.35, vp_color=(0.08, 0.26, 0.62)),
        "ic_black": _make_pbr("IC_Package", (0.05, 0.05, 0.06), roughness=0.55, vp_color=(0.14, 0.14, 0.16)),
        "term_green": _make_pbr("Screw_Term_Green", (0.04, 0.36, 0.12), roughness=0.45, vp_color=(0.12, 0.54, 0.24)),
        "probe_body": _make_pbr("NPK_Epoxy_Body", (0.05, 0.055, 0.06), roughness=0.5, vp_color=(0.045, 0.048, 0.055)),
        "steel": _make_pbr("NPK_Steel_Prong", (0.62, 0.65, 0.68), roughness=0.25, metallic=0.95, vp_color=(0.76, 0.79, 0.82)),
        "silk_white": _make_pbr("Module_Silk_White", (0.92, 0.92, 0.92), roughness=0.4, vp_color=(0.98, 0.98, 0.98)),
        "label_bg": _make_pbr("Label_Card_Bg", (0.12, 0.13, 0.15), roughness=0.7, vp_color=(0.06, 0.07, 0.09)),
    }

def add_box(name, loc, dims, mat, col):
    # Create a centered box mesh at world loc with (dx, dy, dz) dimensions.
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dims[0]
        v.co.y *= dims[1]
        v.co.z *= dims[2]
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_cylinder(name, loc, radius, depth, mat, col, rot=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=radius, radius2=radius, depth=depth)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_wire(name, points, mat, col, radius=0.00065):
    # Create a smooth 3D tubular wire curve passing cleanly through control points.
    curve = bpy.data.curves.new(name + "_Curve", type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 12
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    curve.use_fill_caps = True
    spline = curve.splines.new("NURBS")
    spline.points.add(len(points) - 1)
    for i, pt in enumerate(points):
        spline.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    spline.use_endpoint_u = True
    spline.order_u = min(3, len(points))
    obj = bpy.data.objects.new(name, curve)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_breadboard_pin_plug(name, letter, row_num, col, mats, sleeve_mat=None):
    # Place a male DuPont pin boot seated cleanly in a breadboard hole and return wire exit point.
    x, y = hole_xy(letter, row_num)
    z_top = spec.BODY_TOP
    add_box(name + "_Pin", (x, y, z_top - 0.0008), (0.0006, 0.0006, 0.0032), mats["metal"], col)
    add_box(name + "_Boot", (x, y, z_top + 0.0046), (0.0021, 0.0021, 0.0072), mats["dupont"], col)
    if sleeve_mat is not None:
        add_box(name + "_Band", (x, y, z_top + 0.0074), (0.00225, 0.00225, 0.0018), sleeve_mat, col)
    return (x, y, z_top + 0.0082)

def add_text_label(name, text, loc, size, mat, col, align_x="CENTER"):
    # Create a flat upright text mesh label at world loc.
    import os
    font_path = r"C:\Windows\Fonts\arialbd.ttf"
    font = bpy.data.fonts.load(font_path, check_existing=True) if os.path.exists(font_path) else None
    curve = bpy.data.curves.new(name + "_Font", type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = align_x
    curve.align_y = "CENTER"
    curve.resolution_u = 3
    if font:
        curve.font = font
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj
