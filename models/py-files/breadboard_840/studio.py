# Studio lighting, backdrop, and camera setup for clean preview renders.
import bpy
from mathutils import Vector

def _aim_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def _add_area_light(name, collection, loc, target, energy, size_x, size_y, color=(1.0, 1.0, 1.0)):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = size_x
    data.size_y = size_y
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    _aim_at(obj, target)
    collection.objects.link(obj)
    return obj

def setup_studio(scene, studio_col):
    # Configure EEVEE studio lighting, blue workbench surface, and cameras.
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("Studio_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.55, 0.65, 0.80, 1.0)
        bg.inputs["Strength"].default_value = 0.22
    scene.world = world

    # Blue matte surface matching the reference photo contrast.
    bpy.ops.mesh.primitive_plane_add(size=1.4, location=(0.0, 0.0, -0.0001))
    floor = bpy.context.active_object
    floor.name = "Studio_Backdrop"
    for col in list(floor.users_collection):
        col.objects.unlink(floor)
    studio_col.objects.link(floor)
    mat = bpy.data.materials.new("Studio_Blue_Mat")
    mat.diffuse_color = (0.16, 0.17, 0.19, 1.0)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.20, 0.62, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    floor.data.materials.append(mat)
    floor.hide_viewport = True

    _add_area_light("Key_Light", studio_col, (-0.12, -0.18, 0.28), (0.0, 0.0, 0.005), 1.85, 0.26, 0.18, (1.0, 0.99, 0.96))
    _add_area_light("Fill_Light", studio_col, (0.20, 0.14, 0.22), (0.0, 0.0, 0.005), 0.75, 0.30, 0.20, (0.92, 0.96, 1.0))
    _add_area_light("Rim_Light", studio_col, (0.02, 0.24, 0.12), (0.0, 0.0, 0.005), 0.55, 0.32, 0.08, (1.0, 1.0, 1.0))

    # Hero 3/4 camera framed cleanly on breadboard + sensors + Power Manager + battery + solar + microSD.
    cam_data = bpy.data.cameras.new("Hero_Camera")
    cam_data.lens = 48.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 10.0
    cam_data.display_size = 0.025
    cam_obj = bpy.data.objects.new("Hero_Camera", cam_data)
    cam_obj.location = (0.185, -0.345, 0.405)
    _aim_at(cam_obj, (0.072, 0.002, 0.008))
    studio_col.objects.link(cam_obj)
    scene.camera = cam_obj

    # Top-down orthographic camera centered cleanly across all hardware modules including solar panel.
    top_data = bpy.data.cameras.new("Top_Verify_Camera")
    top_data.type = "ORTHO"
    top_data.ortho_scale = 0.410
    top_data.clip_start = 0.01
    top_data.clip_end = 10.0
    top_data.display_size = 0.025
    top_obj = bpy.data.objects.new("Top_Verify_Camera", top_data)
    top_obj.location = (0.076, 0.000, 0.25)
    top_obj.rotation_euler = (0.0, 0.0, 0.0)
    studio_col.objects.link(top_obj)
    return cam_obj, top_obj
