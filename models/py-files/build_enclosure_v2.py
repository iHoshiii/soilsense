# Entry script to build the stepped SoilSense enclosure, export STLs, and render previews.
import math
import os
import sys
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from breadboard_840.wire_utils import build_wire_materials
from enclosure_v2 import spec
from enclosure_v2.accessories_mesh import add_lid_labels, create_oled_door, create_solar_corner_locks
from enclosure_v2.base_mesh import create_base_tray
from enclosure_v2.fit_check import populate_hardware_fit_check
from enclosure_v2.lid_mesh import create_lid, create_short_button_caps
from enclosure_v2.solar_and_wires import add_enclosure_wires_and_probes
from enclosure_v2.strain_relief import create_cable_clamp_bars
from enclosure_v2.studio import build_enclosure_materials, setup_enclosure_studio

def _clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

def _export_stl(objs, path):
    # Export one or more manifold mesh objects as a millimeter-scale STL.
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

def _configure_viewports(cam):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.clip_start = 0.005
            sp.clip_end = 50.0
            sp.shading.type = "SOLID"
            sp.shading.light = "STUDIO"
            sp.shading.color_type = "MATERIAL"
            sp.overlay.show_overlays = False
            sp.region_3d.view_location = (0.0, 0.0, 0.03)
            sp.region_3d.view_distance = 0.38
            sp.region_3d.view_rotation = cam.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"

def main():
    _clear_scene()
    scene = bpy.context.scene
    scene.name = "SoilSense Stepped Enclosure v2"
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
    caps = create_short_button_caps(lid_col, wmats["btn_blue"], wmats["white"])
    door = create_oled_door(lid_col, emats["latch"])
    locks = create_solar_corner_locks(lid_col, emats["latch"])
    clamps = create_cable_clamp_bars(base_col, emats["latch"])
    add_lid_labels(lid_col, lid, door, emats["accent"], wmats["silk_white"])
    populate_hardware_fit_check(fit_col, wmats)
    add_enclosure_wires_and_probes(wire_col, wmats, lid_obj=lid)

    models_dir = os.path.dirname(SCRIPT_DIR)
    print_dir = os.path.join(models_dir, "print-files")
    os.makedirs(print_dir, exist_ok=True)
    base_stl = os.path.join(print_dir, "soilsense_enclosure_v2_base.stl")
    lid_stl = os.path.join(print_dir, "soilsense_enclosure_v2_lid.stl")
    btn_stl = os.path.join(print_dir, "soilsense_enclosure_v2_buttons.stl")
    acc_stl = os.path.join(print_dir, "soilsense_enclosure_v2_locks_and_door.stl")
    _export_stl(base, base_stl)
    _export_stl(lid, lid_stl)
    _export_stl(caps, btn_stl)
    _export_stl([door, *locks, *clamps], acc_stl)

    for child in (*caps, door, *locks):
        child.parent = lid

    # Render CLOSED 3/4 view (stepped profile, OLED sun-shield closed, solar locked on high deck).
    hero_cam, top_cam = setup_enclosure_studio(scene, studio_col)
    scene.camera = hero_cam
    closed_img = os.path.join(models_dir, "images", "soilsense_enclosure_v2_closed.png")
    scene.render.filepath = closed_img
    bpy.ops.render.render(write_still=True)

    # Render EXPLODED 3/4 view (lid lifted +58 mm, OLED door open 118 deg, solar lock & clamp lifted).
    lid.location.z = 0.058
    door.rotation_euler.y = -math.radians(118.0)
    locks[3].location.z = 0.012
    clamps[0].location.z = 0.010
    asm_img = os.path.join(models_dir, "images", "soilsense_enclosure_v2_assembly.png")
    scene.render.filepath = asm_img
    bpy.ops.render.render(write_still=True)

    # Render top-down internal layout with lid assembly hidden.
    lid_col.hide_render = True
    for o in wire_col.objects:
        if o.parent == lid:
            o.hide_render = True
    scene.camera = top_cam
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.resolution_x = 1900
    scene.render.resolution_y = 2200
    lay_img = os.path.join(models_dir, "images", "soilsense_enclosure_v2_layout.png")
    scene.render.filepath = lay_img
    bpy.ops.render.render(write_still=True)
    lid_col.hide_render = False
    for o in wire_col.objects:
        o.hide_render = False

    # Save .blend in CLOSED operational view (rotate Enclosure_OLED_Door on Y to swing open/closed).
    lid.location.z = 0.0
    door.rotation_euler.y = 0.0
    locks[3].location.z = 0.0
    clamps[0].location.z = 0.0
    scene.camera = hero_cam
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    _configure_viewports(hero_cam)
    blend_path = os.path.join(models_dir, "blend-files", "soilsense_enclosure_v2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    print(f"SAVED: {blend_path} | STLs: base={os.path.getsize(base_stl)}B lid={os.path.getsize(lid_stl)}B btns={os.path.getsize(btn_stl)}B acc={os.path.getsize(acc_stl)}B")

if __name__ == "__main__":
    main()
