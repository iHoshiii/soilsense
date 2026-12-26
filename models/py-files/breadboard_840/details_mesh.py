# Secondary breadboard parts: adhesive foam pad, backing liner, and dovetails.
import bpy
import bmesh
from . import spec

def _add_prism(bm, pts_2d, z0, z1):
    # Extrude a 2D polygon into a closed vertical prism from z0 to z1.
    bot = [bm.verts.new((x, y, z0)) for x, y in pts_2d]
    top = [bm.verts.new((x, y, z1)) for x, y in pts_2d]
    n = len(pts_2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)

def _make_box_obj(name, collection, mat, sx, sy, z0, z1):
    # Build a centered rectangular slab from z0 to z1.
    bm = bmesh.new()
    hx, hy = sx * 0.5, sy * 0.5
    _add_prism(bm, ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)), z0, z1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    collection.objects.link(obj)
    return obj

def create_backing_layers(collection, mats):
    # Create the double-sided adhesive foam pad and peel-off backing liner.
    inset = 0.0016
    sx = spec.LENGTH - inset
    sy = spec.WIDTH - inset
    foam = _make_box_obj("Breadboard_Foam_Pad", collection, mats["foam"], sx, sy, spec.LINER_HEIGHT, spec.PAD_HEIGHT)
    liner = _make_box_obj("Breadboard_Backing_Liner", collection, mats["liner"], sx, sy, 0.0, spec.LINER_HEIGHT)
    return foam, liner

def create_dovetail_tabs(collection, mats):
    # Build interlocking trapezoidal dovetail tabs along +Y and +X walls.
    bm = bmesh.new()
    y0 = spec.WIDTH * 0.5 - 0.0002
    y1 = spec.WIDTH * 0.5 + 0.0015
    z0, z1 = 0.0015, 0.0056
    for cx in spec.DOVETAIL_X:
        pts = ((cx - 0.0012, y0), (cx + 0.0012, y0), (cx + 0.0018, y1), (cx - 0.0018, y1))
        _add_prism(bm, pts, z0, z1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Breadboard_Dovetail_Tabs_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Breadboard_Dovetail_Tabs", mesh)
    obj.data.materials.append(mats["body"])
    collection.objects.link(obj)
    return obj

def cut_dovetail_slots(body_obj, collection):
    # Cut matching recessed dovetail slots along the -Y and -X walls.
    bm = bmesh.new()
    y_out = -spec.WIDTH * 0.5 - 0.0006
    y_in = -spec.WIDTH * 0.5 + 0.0017
    z0, z1 = 0.0008, 0.0058
    for cx in spec.DOVETAIL_X:
        pts = ((cx - 0.00135, y_out), (cx + 0.00135, y_out), (cx + 0.00195, y_in), (cx - 0.00195, y_in))
        _add_prism(bm, pts, z0, z1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    cutter_mesh = bpy.data.meshes.new("_Slot_Cutter_Mesh")
    bm.to_mesh(cutter_mesh)
    bm.free()
    cutter = bpy.data.objects.new("_Slot_Cutter", cutter_mesh)
    collection.objects.link(cutter)

    mod = body_obj.modifiers.new("DovetailSlots", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutter

    bpy.context.view_layer.objects.active = body_obj
    body_obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    body_obj.select_set(False)
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(cutter_mesh)
