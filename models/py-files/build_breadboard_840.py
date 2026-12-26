# Entry script to generate the 840-pin breadboard .blend model and preview render.
import math
import os
import sys
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from breadboard_840 import spec
from breadboard_840.materials import build_materials
from breadboard_840.body_mesh import create_body_object
from breadboard_840.details_mesh import create_backing_layers, create_dovetail_tabs, cut_dovetail_slots
from breadboard_840.silkscreen import create_silkscreen
from breadboard_840.npk_wiring import build_npk_wiring
from breadboard_840.studio import setup_studio

def _clear_scene():
    # Keep default UI workspaces so saved viewport framing and shading persist on open.
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

def _configure_viewports(top_cam):
    # Match test.blend view: clean top-down ortho camera, Solid Flat Material color, overlays off.
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.clip_start = 0.005
            space.clip_end = 50.0
            space.shading.type = "SOLID"
            space.shading.light = "FLAT"
            space.shading.color_type = "MATERIAL"
            space.shading.background_type = "THEME"
            space.overlay.show_overlays = False
            space.region_3d.view_location = (0.0, 0.0, 0.005)
            space.region_3d.view_distance = 0.24
            space.region_3d.view_rotation = top_cam.rotation_euler.to_quaternion()
            space.region_3d.view_perspective = "CAMERA"

def main():
    _clear_scene()
    scene = bpy.context.scene
    scene.name = "Breadboard 840-Pin"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    board_col = bpy.data.collections.new("Breadboard_840")
    silk_col = bpy.data.collections.new("Silkscreen")
    studio_col = bpy.data.collections.new("Studio")
    scene.collection.children.link(board_col)
    board_col.children.link(silk_col)
    scene.collection.children.link(studio_col)

    mats = build_materials()
    root = bpy.data.objects.new("Breadboard_840_Root", None)
    root.empty_display_size = 0.015
    root["tie_points"] = spec.COLS * 10 + 200
    root["terminal_points"] = spec.COLS * 10
    root["rail_points"] = 200
    root["pitch_mm"] = 2.54
    root["dimensions_mm"] = f"{spec.LENGTH * 1000:.1f} x {spec.WIDTH * 1000:.1f} x {spec.HEIGHT * 1000:.1f}"
    board_col.objects.link(root)

    body = create_body_object(board_col, mats)
    cut_dovetail_slots(body, board_col)
    tabs = create_dovetail_tabs(board_col, mats)
    foam, liner = create_backing_layers(board_col, mats)
    silk_objs = create_silkscreen(silk_col, mats)

    for child in (body, tabs, foam, liner, *silk_objs):
        child.parent = root
    # Rotate board vertically (+90 deg) so row 1 starts at top, LEFT (J-F) is left, RIGHT (E-A) is right.
    root.rotation_euler = (0.0, 0.0, math.pi * 0.5)
    build_npk_wiring(scene)

    hero_cam, top_cam = setup_studio(scene, studio_col)
    models_dir = os.path.dirname(SCRIPT_DIR)
    blend_path = os.path.join(models_dir, "blend-files", "breadboard_840.blend")
    img_path = os.path.join(models_dir, "images", "breadboard_840.png")
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    os.makedirs(os.path.dirname(img_path), exist_ok=True)

    scene.camera = hero_cam
    scene.render.filepath = img_path
    bpy.ops.render.render(write_still=True)

    # Save .blend in test.blend style: active top-down ortho camera, Workbench Standard, overlays off.
    scene.camera = top_cam
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.color_type = "MATERIAL"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.resolution_x = 2600
    scene.render.resolution_y = 1850
    _configure_viewports(top_cam)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)

    # Optionally render a top-down Workbench verification image matching the saved Blender view.
    if "--verify-top" in sys.argv:
        top_path = sys.argv[sys.argv.index("--verify-top") + 1]
        scene.render.filepath = top_path
        bpy.ops.render.render(write_still=True)

    term, rails = spec.all_hole_coords()
    print(f"SAVED: {blend_path}")
    print(f"RENDERED: {img_path}")
    print(f"HOLES: {len(term)} terminal + {len(rails)} rail = {len(term) + len(rails)} total")

if __name__ == "__main__":
    main()
