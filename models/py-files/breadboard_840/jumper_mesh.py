# Preformed flat U-shaped solid-core breadboard jumper wire builder.
import bpy
from mathutils import Vector
from . import spec
from .wire_utils import hole_xy

def _add_poly_wire(name, points, mat, col, radius):
    # Build a crisp flat bent wire using a beveled POLY curve with small corner chamfers.
    pts = [Vector(p) for p in points]
    chamfered = [pts[0]]
    for i in range(1, len(pts) - 1):
        v_prev = pts[i - 1] - pts[i]
        v_next = pts[i + 1] - pts[i]
        d = min(0.0007, v_prev.length * 0.35, v_next.length * 0.35)
        chamfered.append(pts[i] + v_prev.normalized() * d)
        chamfered.append(pts[i] + v_next.normalized() * d)
    chamfered.append(pts[-1])
    curve = bpy.data.curves.new(name + "_Curve", type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(chamfered) - 1)
    for i, pt in enumerate(chamfered):
        spline.points[i].co = (pt.x, pt.y, pt.z, 1.0)
    obj = bpy.data.objects.new(name, curve)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    return obj

def add_solid_jumper(name, start_pin, end_pin, mid_xy, z_clear, mat, col, mats):
    # Build a flat U-shaped solid-core breadboard jumper with bare silver tips (no DuPont boots).
    x0, y0 = hole_xy(*start_pin)
    x1, y1 = hole_xy(*end_pin)
    z_top = spec.BODY_TOP
    z_run = z_top + z_clear
    z_in = z_top - 0.0022
    pts = [(x0, y0, z_in), (x0, y0, z_run)] + [(x, y, z_run) for x, y in mid_xy] + [(x1, y1, z_run), (x1, y1, z_in)]
    _add_poly_wire(name + "_Core", pts, mats["metal"], col, 0.00032)
    flat_pts = [(x0, y0, z_run)] + [(x, y, z_run) for x, y in mid_xy] + [(x1, y1, z_run)]
    p_start, p_next = Vector(flat_pts[0]), Vector(flat_pts[1])
    p_end, p_prev = Vector(flat_pts[-1]), Vector(flat_pts[-2])
    d0 = min(0.0009, (p_next - p_start).length * 0.35)
    d1 = min(0.0009, (p_prev - p_end).length * 0.35)
    ins_pts = [tuple(p_start + (p_next - p_start).normalized() * d0)] + flat_pts[1:-1] + [tuple(p_end + (p_prev - p_end).normalized() * d1)]
    return _add_poly_wire(name, ins_pts, mat, col, 0.00058)
