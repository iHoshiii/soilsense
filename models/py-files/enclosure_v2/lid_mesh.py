# Manifold 3D-printable lid with top solar cradle, button guide sleeves, and captive plungers.
import os
import bpy
from . import spec
from .base_mesh import _apply_bool, _box_mesh, _cyl_mesh

def _emboss_text(name, text, loc, size, col, mat):
    font_path = r"C:\Windows\Fonts\arialbd.ttf"
    font = bpy.data.fonts.load(font_path, check_existing=True) if os.path.exists(font_path) else None
    curve = bpy.data.curves.new(name + "_Font", type="FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = 0.0003
    curve.resolution_u = 3
    if font:
        curve.font = font
    obj = bpy.data.objects.new(name, curve)
    obj.location = loc
    col.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)
    obj.data.materials.append(mat)
    return obj

def create_lid(col, mat, accent_mat):
    # Build lid plate with inner alignment lip, top solar panel corner cradle, and button guide sleeves.
    z_lid = spec.BASE_H + spec.LID_H * 0.5
    lid = _box_mesh("Enclosure_Lid", (0.0, 0.0, z_lid), (spec.OUTER_W, spec.OUTER_L, spec.LID_H))
    col.objects.link(lid)

    bev = lid.modifiers.new("LidBevel", "BEVEL")
    bev.width = 0.0010
    bev.segments = 2
    bpy.context.view_layer.objects.active = lid
    lid.select_set(True)
    bpy.ops.object.modifier_apply(modifier=bev.name)
    lid.select_set(False)

    # Inner alignment step lip inset by 0.35 mm for snug dust-resistant fit.
    lip_w = spec.INNER_W - 2.0 * spec.LIP_TOL
    lip_l = spec.INNER_L - 2.0 * spec.LIP_TOL
    z_lip = spec.BASE_H - spec.LIP_DEPTH * 0.5 + 0.0004
    _apply_bool(lid, _box_mesh("_LipOut", (0.0, 0.0, z_lip), (lip_w, lip_l, spec.LIP_DEPTH + 0.0008)), "UNION", col)
    _apply_bool(lid, _box_mesh("_LipIn", (0.0, 0.0, z_lip - 0.0004), (lip_w - 2.0 * spec.LIP_THICK, lip_l - 2.0 * spec.LIP_THICK, spec.LIP_DEPTH + 0.0016)), "DIFFERENCE", col)

    # 0.5 mm debossed corner alignment grooves on lid top for VHB-taping the solar panel (prints 100% flat!).
    sx, sy = spec.SOLAR_LID_XY
    sw, sh = spec.SOLAR_LID_WH
    gz = spec.TOTAL_H - 0.00025
    for dx in (-1.0, 1.0):
        for dy in (-1.0, 1.0):
            ex = sx + dx * (sw * 0.5 + 0.0008)
            ey = sy + dy * (sh * 0.5 + 0.0008)
            _apply_bool(lid, _box_mesh(f"_SolGrX_{dx}_{dy}", (ex - dx * 0.006, ey, gz), (0.014, 0.0014, 0.0010)), "DIFFERENCE", col)
            _apply_bool(lid, _box_mesh(f"_SolGrY_{dx}_{dy}", (ex, ey - dy * 0.006, gz), (0.0014, 0.014, 0.0010)), "DIFFERENCE", col)

    # Two downward guide sleeves under the lid for smooth captive button plungers.
    sleeve_h = 0.0080
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _cyl_mesh("_Slv_" + bname, (bx, by, spec.BASE_H - sleeve_h * 0.5 + 0.0005), spec.BTN_HOLE_R + 0.0018, sleeve_h + 0.001), "UNION", col)

    # Corner M3 holes + countersinks, OLED window, button bores, and solar cable pass-through slot.
    for idx, (bx, by) in enumerate(spec.BOSS_XY):
        _apply_bool(lid, _cyl_mesh(f"_LipClr_{idx}", (bx, by, spec.BASE_H - 0.0015), spec.BOSS_R + 0.0008, 0.004), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidHole_{idx}", (bx, by, z_lid), spec.LID_HOLE_R, spec.LID_H + 0.006), "DIFFERENCE", col)
        _apply_bool(lid, _cyl_mesh(f"_LidCS_{idx}", (bx, by, spec.TOTAL_H - 0.0008), spec.LID_CSINK_R, 0.0020), "DIFFERENCE", col)

    ox, oy = spec.OLED_WIN_XY
    ow, oh = spec.OLED_WIN_WH
    _apply_bool(lid, _box_mesh("_OLEDWin", (ox, oy, z_lid), (ow, oh, spec.LID_H + 0.006)), "DIFFERENCE", col)
    for bname, (bx, by) in (("Scan", spec.SCAN_BTN_XY), ("View", spec.VIEW_BTN_XY)):
        _apply_bool(lid, _cyl_mesh("_Btn_" + bname, (bx, by, spec.BASE_H - 0.003), spec.BTN_HOLE_R, 0.020), "DIFFERENCE", col)
    _apply_bool(lid, _box_mesh("_SolarWireHole", (spec.SOLAR_SLOT_XY[0], spec.SOLAR_SLOT_XY[1], z_lid), (0.008, 0.012, spec.LID_H + 0.006)), "DIFFERENCE", col)

    lid.data.materials.append(mat)

    z_txt = spec.TOTAL_H + 0.0003
    labels = (
        ("LidLbl_Title", "SOILSENSE", (-0.042, 0.080, z_txt), 0.0068),
        ("LidLbl_Scan", "SCAN", (spec.SCAN_BTN_XY[0] - 0.012, spec.SCAN_BTN_XY[1], z_txt), 0.0030),
        ("LidLbl_View", "VIEW", (spec.VIEW_BTN_XY[0] - 0.012, spec.VIEW_BTN_XY[1], z_txt), 0.0030),
        ("LidLbl_OLED", "0.96 OLED", (ox, oy - oh * 0.5 - 0.0042, z_txt), 0.0026),
        ("LidLbl_BNC", "pH BNC", (0.031, -0.088, z_txt), 0.0028),
        ("LidLbl_NPK", "NPK", (0.004, -0.088, z_txt), 0.0028),
        ("LidLbl_Moist", "MOIST", (-0.026, -0.088, z_txt), 0.0028),
        ("LidLbl_Temp", "TEMP", (-0.052, -0.088, z_txt), 0.0028),
        ("LidLbl_SD", "microSD", (0.064, spec.SD_SLOT_Y, z_txt), 0.0026),
    )
    for lname, text, loc, sz in labels:
        lbl = _emboss_text(lname, text, loc, sz, col, accent_mat)
        lbl.parent = lid
    return lid

def create_button_plungers(col, scan_mat, view_mat):
    # Build two 3D-printable captive button plungers bridging the 25 mm gap from lid down to breadboard buttons.
    # Bottom rests at Z=20.4 mm (on tactile switch cap), flange catches under lid sleeve, top protrudes +3 mm above lid.
    z_bot = 0.0204
    z_top = spec.TOTAL_H + 0.0030
    shaft_h = z_top - z_bot
    plungers = []
    for pname, (bx, by), mat in (("Plunger_Scan", spec.SCAN_BTN_XY, scan_mat), ("Plunger_View", spec.VIEW_BTN_XY, view_mat)):
        p = _cyl_mesh(pname, (bx, by, z_bot + shaft_h * 0.5), spec.PLUNGER_R, shaft_h)
        col.objects.link(p)
        flange = _cyl_mesh("_Flg_" + pname, (bx, by, spec.BASE_H - 0.0102), spec.BTN_HOLE_R + 0.0014, 0.0024)
        _apply_bool(p, flange, "UNION", col)
        p.data.materials.append(mat)
        plungers.append(p)
    return plungers
