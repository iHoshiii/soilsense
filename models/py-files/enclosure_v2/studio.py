# Studio lighting, materials, and presentation cameras for the 3D-printable enclosure.
import bpy
from mathutils import Vector
from breadboard_840.materials import _make_pbr

def build_enclosure_materials():
    # Matte charcoal-slate base, light-stone stepped lid, dark-graphite door/locks, and navy labels.
    return {
        "base": _make_pbr("Enclosure_Base_PETG", (0.14, 0.17, 0.20), roughness=0.48, vp_color=(0.24, 0.28, 0.32)),
        "lid": _make_pbr("Enclosure_Lid_PETG", (0.72, 0.74, 0.73), roughness=0.45, vp_color=(0.84, 0.86, 0.85)),
        "latch": _make_pbr("Enclosure_Latch_PETG", (0.11, 0.13, 0.16), roughness=0.42, vp_color=(0.18, 0.21, 0.25)),
        "accent": _make_pbr("Enclosure_Embossed", (0.06, 0.16, 0.24), roughness=0.40, vp_color=(0.14, 0.28, 0.40)),
    }

def _aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def _light(name, col, loc, target, energy, sx, sy):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = sx
    data.size_y = sy
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    _aim(obj, target)
    col.objects.link(obj)

def setup_enclosure_studio(scene, studio_col):
    # Configure EEVEE lighting, hero 3/4 exploded camera, and top-down orthographic layout camera.
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("Enclosure_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.62, 0.70, 0.80, 1.0)
        bg.inputs["Strength"].default_value = 0.28
    scene.world = world

    bpy.ops.mesh.primitive_plane_add(size=1.8, location=(0.0, 0.0, -0.0002))
    floor = bpy.context.active_object
    floor.name = "Enclosure_Floor"
    for c in list(floor.users_collection):
        c.objects.unlink(floor)
    studio_col.objects.link(floor)
    fmat = _make_pbr("Enclosure_Floor_Mat", (0.05, 0.22, 0.54), roughness=0.82, vp_color=(0.16, 0.17, 0.19))
    floor.data.materials.append(fmat)
    floor.hide_viewport = True

    _light("Enc_Key", studio_col, (-0.18, -0.26, 0.36), (0.0, 0.0, 0.03), 3.6, 0.36, 0.24)
    _light("Enc_Fill", studio_col, (0.28, 0.20, 0.30), (0.0, 0.0, 0.03), 1.4, 0.40, 0.28)
    _light("Enc_Rim", studio_col, (0.0, 0.32, 0.18), (0.0, 0.0, 0.03), 1.0, 0.42, 0.12)

    cam_d = bpy.data.cameras.new("Hero_Enclosure_Cam")
    cam_d.lens = 46.0
    cam_d.clip_start = 0.01
    cam_d.clip_end = 10.0
    cam_d.display_size = 0.025
    hero = bpy.data.objects.new("Hero_Enclosure_Cam", cam_d)
    hero.location = (0.295, -0.495, 0.460)
    _aim(hero, (0.0, -0.030, 0.054))
    studio_col.objects.link(hero)

    top_d = bpy.data.cameras.new("Top_Layout_Cam")
    top_d.type = "ORTHO"
    top_d.ortho_scale = 0.355
    top_d.clip_start = 0.01
    top_d.clip_end = 10.0
    top_d.display_size = 0.025
    top = bpy.data.objects.new("Top_Layout_Cam", top_d)
    top.location = (0.0, -0.052, 0.35)
    studio_col.objects.link(top)
    return hero, top
