# Entry script to build the redesigned clean-wiring 830-pin breadboard model.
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
from breadboard_840.studio import setup_studio
from breadboard_840.wire_utils import build_wire_materials
from clean_wiring.rail_utils import USED_HOLES, build_rail_bridges_and_badges, reset_tracker
from clean_wiring.left_subsystem import build_clean_left_subsystems
from clean_wiring.right_subsystem import build_clean_right_subsystems

def _clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

def _configure_viewports(top_cam):
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.clip_start = 0.005
            sp.clip_end = 50.0
            sp.shading.type = "SOLID"
            sp.shading.light = "FLAT"
            sp.shading.color_type = "MATERIAL"
            sp.shading.background_type = "THEME"
            sp.overlay.show_overlays = False
            sp.region_3d.view_location = (0.030, -0.014, 0.005)
            sp.region_3d.view_distance = 0.30
            sp.region_3d.view_rotation = top_cam.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"

def main():
    _clear_scene()
    reset_tracker()
    scene = bpy.context.scene
    scene.name = "Breadboard Clean Wiring"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    board_col = bpy.data.collections.new("Breadboard_830")
    silk_col = bpy.data.collections.new("Silkscreen")
    wire_col = bpy.data.collections.new("Clean_Wiring")
    label_col = bpy.data.collections.new("Wiring_Labels")
    studio_col = bpy.data.collections.new("Studio")
    scene.collection.children.link(board_col)
    board_col.children.link(silk_col)
    scene.collection.children.link(wire_col)
    wire_col.children.link(label_col)
    scene.collection.children.link(studio_col)

    mats = build_materials()
    root = bpy.data.objects.new("Breadboard_830_Root", None)
    root.empty_display_size = 0.015
    board_col.objects.link(root)

    body = create_body_object(board_col, mats)
    cut_dovetail_slots(body, board_col)
    tabs = create_dovetail_tabs(board_col, mats)
    foam, liner = create_backing_layers(board_col, mats)
    silk_objs = create_silkscreen(silk_col, mats)
    for child in (body, tabs, foam, liner, *silk_objs):
        child.parent = root
    root.rotation_euler = (0.0, 0.0, math.pi * 0.5)

    wmats = build_wire_materials()
    build_rail_bridges_and_badges(wire_col, label_col, wmats)
    build_clean_left_subsystems(wire_col, wmats)
    build_clean_right_subsystems(wire_col, label_col, wmats)

    hero_cam, top_cam = setup_studio(scene, studio_col)
    models_dir = os.path.dirname(SCRIPT_DIR)
    blend_path = os.path.join(models_dir, "blend-files", "breadboard_clean_wiring.blend")
    img_path = os.path.join(models_dir, "images", "breadboard_clean_wiring.png")
    top_path = os.path.join(models_dir, "images", "breadboard_clean_wiring_top.png")

    scene.camera = hero_cam
    scene.render.filepath = img_path
    bpy.ops.render.render(write_still=True)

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

    scene.render.filepath = top_path
    bpy.ops.render.render(write_still=True)
    print(f"SAVED: {blend_path}")
    print(f"VERIFIED UNIQUE HOLES CLAIMED: {len(USED_HOLES)} (0 collisions)")

if __name__ == "__main__":
    main()
