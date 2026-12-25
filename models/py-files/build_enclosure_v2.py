# Entry script to build the sleek, ruler-accurate SoilSense enclosure v2, STLs, and renders.
import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from breadboard_840.wire_utils import build_wire_materials
from enclosure_v2.accessories_mesh import add_lid_labels, create_hinge_pin, create_oled_door, create_solar_corner_locks
from enclosure_v2.base_mesh import create_base_tray
from enclosure_v2.fit_check import add_lid_mounted_ui, populate_hardware_fit_check
from enclosure_v2.lid_mesh import create_lid
from enclosure_v2.screws_mesh import create_printable_screws, export_accessories_flat
from enclosure_v2.solar_and_wires import add_enclosure_wires_and_probes
from enclosure_v2.studio import build_enclosure_materials, setup_enclosure_studio

def _clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

def _export_stl(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    items = objs if isinstance(objs, (list, tuple)) else [objs]
    for o in items:
        o.select_set(True)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1000.0)
    for o in items:
        o.select_set(False)
    bpy.context.view_layer.update()

def _export_screws_upright(screws, pin, path):
    # Export all 10 PH2 screws head-down (Z=0) in a grid + 2 hinge pins (main + spare) flat on Z=0.
    saved = [(o, o.location.copy(), o.rotation_euler.copy()) for o in (*screws, pin)]
    for idx, o in enumerate(screws):
        o.rotation_euler = (math.pi, 0.0, 0.0)
        o.location = ((idx % 4) * 0.014, (idx // 4) * 0.014, 0.0036)
    pin.rotation_euler = (0.0, 0.0, math.pi * 0.5)
    pin.location = (0.036, 0.028, 0.00068)
    spare = pin.copy()
    spare.data = pin.data.copy()
    spare.location = (0.036, 0.035, 0.00068)
    bpy.context.scene.collection.objects.link(spare)
    _export_stl([*screws, pin, spare], path)
    smesh = spare.data
    bpy.data.objects.remove(spare, do_unlink=True)
    bpy.data.meshes.remove(smesh)
    for o, loc, rot in saved:
        o.location, o.rotation_euler = loc, rot
    bpy.context.view_layer.update()

def _configure_viewports(cam):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.clip_start, sp.clip_end = 0.005, 50.0
            sp.shading.type, sp.shading.light, sp.shading.color_type = "SOLID", "STUDIO", "MATERIAL"
            sp.overlay.show_overlays = False
            sp.region_3d.view_location = (0.0, 0.0, 0.03)
            sp.region_3d.view_distance = 0.38
            sp.region_3d.view_rotation = cam.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"

def main():
    _clear_scene()
    scene = bpy.context.scene
    scene.name = "SoilSense Enclosure v2"
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    base_col = bpy.data.collections.new("Enclosure_Base")
    lid_col = bpy.data.collections.new("Enclosure_Lid_And_Locks")
    fit_col = bpy.data.collections.new("Internal_Hardware_Fit_Check")
    wire_col = bpy.data.collections.new("Assembly_Wires_And_Solar")
    studio_col = bpy.data.collections.new("Studio")
    for c in (base_col, lid_col, fit_col, wire_col, studio_col):
        scene.collection.children.link(c)

    emats = build_enclosure_materials()
    wmats = build_wire_materials()
    base = create_base_tray(base_col, emats["base"])
    lid = create_lid(lid_col, emats["lid"])
    door = create_oled_door(lid_col, emats["latch"])
    locks = create_solar_corner_locks(lid_col, emats["latch"])
    lid_screws = create_printable_screws(lid_col, emats["accent"])
    hinge_pin = create_hinge_pin(lid_col, emats["accent"])
    add_lid_labels(lid_col, lid, door, emats["accent"], wmats["silk_white"])
    populate_hardware_fit_check(fit_col, wmats)
    add_lid_mounted_ui(fit_col, wmats, lid)
    add_enclosure_wires_and_probes(wire_col, wmats, lid_obj=lid)

    models_dir = os.path.dirname(SCRIPT_DIR)
    print_dir = os.path.join(models_dir, "print-files")
    os.makedirs(print_dir, exist_ok=True)
    base_stl = os.path.join(print_dir, "soilsense_enclosure_v2_base.stl")
    lid_stl = os.path.join(print_dir, "soilsense_enclosure_v2_lid.stl")
    acc_stl = os.path.join(print_dir, "soilsense_enclosure_v2_locks_and_door.stl")
    scr_stl = os.path.join(print_dir, "soilsense_enclosure_v2_screws.stl")
    _export_stl(base, base_stl)
    lid_min_z = min((lid.matrix_world @ Vector(b)).z for b in lid.bound_box)
    lid.location.z = -lid_min_z
    _export_stl(lid, lid_stl)
    lid.location.z = 0.0
    export_accessories_flat(door, locks, acc_stl, _export_stl)
    _export_screws_upright(lid_screws, hinge_pin, scr_stl)
    for child in (door, hinge_pin, *locks, *lid_screws):
        child.parent = lid

    hero_cam, top_cam = setup_enclosure_studio(scene, studio_col)
    scene.camera = hero_cam
    scene.render.filepath = os.path.join(models_dir, "images", "soilsense_enclosure_v2_closed.png")
    bpy.ops.render.render(write_still=True)

    lid.location.z = 0.060
    door.rotation_euler.y = -math.radians(118.0)
    locks[3].location.z = 0.012
    scene.render.filepath = os.path.join(models_dir, "images", "soilsense_enclosure_v2_assembly.png")
    bpy.ops.render.render(write_still=True)

    for hide in (True, False):
        lid_col.hide_render = hide
        for o in (*wire_col.objects, *fit_col.objects):
            if o.parent == lid:
                o.hide_render = hide
        if hide:
            scene.camera = top_cam
            scene.render.engine = "BLENDER_WORKBENCH"
            scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "MATERIAL"
            scene.display.shading.show_cavity, scene.display.shading.cavity_type = True, "BOTH"
            scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
            scene.render.resolution_x, scene.render.resolution_y = 1900, 2200
            scene.render.filepath = os.path.join(models_dir, "images", "soilsense_enclosure_v2_layout.png")
            bpy.ops.render.render(write_still=True)

    lid.location.z = door.rotation_euler.y = locks[3].location.z = 0.0
    scene.camera = hero_cam
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    _configure_viewports(hero_cam)
    blend_path = os.path.join(models_dir, "blend-files", "soilsense_enclosure_v2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    print(f"SAVED: {blend_path} | STLs: base={os.path.getsize(base_stl)}B lid={os.path.getsize(lid_stl)}B acc={os.path.getsize(acc_stl)}B scr={os.path.getsize(scr_stl)}B")

if __name__ == "__main__":
    main()
