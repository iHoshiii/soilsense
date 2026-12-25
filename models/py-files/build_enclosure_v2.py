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
from enclosure_v2.holster_mesh import create_holster_screws, create_probe_holster_caddy
from enclosure_v2.lid_mesh import create_lid
from enclosure_v2.screws_mesh import create_printable_screws, export_accessories_flat
from enclosure_v2.solar_and_wires import add_enclosure_wires_and_probes
from enclosure_v2.strain_relief import create_cable_clamp_screws, create_internal_cable_clamps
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
    # Export all 17 PH2 screws + 2 locking hinge bolts (main + spare) head-down on Z=0 (support-free).
    saved = [(o, o.location.copy(), o.rotation_euler.copy()) for o in (*screws, pin)]
    for idx, o in enumerate(screws):
        o.rotation_euler, o.location = (math.pi, 0.0, 0.0), ((idx % 5) * 0.014, (idx // 5) * 0.014, 0.0036)
    pin.rotation_euler, pin.location = (math.pi, 0.0, 0.0), (0.028, 0.042, 0.0028)
    spare = pin.copy()
    spare.data, spare.location = pin.data.copy(), (0.042, 0.042, 0.0028)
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
    clamp_bars = create_internal_cable_clamps(base_col, emats["latch"])
    clamp_screws = create_cable_clamp_screws(base_col, emats["accent"])
    holster = create_probe_holster_caddy(base_col, emats["latch"])
    holster_screws = create_holster_screws(base_col, emats["accent"])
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
    stl = lambda n: os.path.join(print_dir, "soilsense_enclosure_v2_" + n + ".stl")
    _export_stl(base, stl("base"))
    for o, tag in ((lid, "lid"), (holster, "holster")):
        o.location.z = -min((o.matrix_world @ Vector(b)).z for b in o.bound_box)
        _export_stl(o, stl(tag))
        o.location.z = 0.0
    export_accessories_flat(door, locks, clamp_bars, stl("locks_and_door"), _export_stl)
    _export_screws_upright([*lid_screws, *clamp_screws, *holster_screws], hinge_pin, stl("screws"))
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
    print(f"SAVED: {blend_path} | 5 STLs exported to {print_dir}")

if __name__ == "__main__":
    main()
