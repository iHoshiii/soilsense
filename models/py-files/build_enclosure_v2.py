# Entry script to build the 3D-printable SoilSense enclosure, export STLs, and render previews.
import math
import os
import sys
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from breadboard_840.wire_utils import build_wire_materials
from enclosure_v2 import spec
from enclosure_v2.base_mesh import create_base_tray
from enclosure_v2.lid_mesh import create_button_plungers, create_lid
from enclosure_v2.fit_check import populate_hardware_fit_check
from enclosure_v2.solar_and_wires import add_enclosure_wires_and_probes
from enclosure_v2.studio import build_enclosure_materials, setup_enclosure_studio

def _clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)

def _export_stl(objs, path, flip_for_print=False):
    # Export one or more manifold mesh objects as a millimeter-scale STL.
    bpy.ops.object.select_all(action="DESELECT")
    items = objs if isinstance(objs, (list, tuple)) else [objs]
    saved = [(o, o.location.copy(), o.rotation_euler.copy()) for o in items]
    for o in items:
        if flip_for_print:
            o.rotation_euler = (math.pi, 0.0, 0.0)
            o.location = (0.0, 0.0, spec.TOTAL_H)
        else:
            o.location = (0.0, 0.0, 0.0)
        o.select_set(True)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = items[0]
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1000.0)
    for o, loc, rot in saved:
        o.select_set(False)
        o.location = loc
        o.rotation_euler = rot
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
            sp.region_3d.view_location = (0.0, 0.0, 0.04)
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
    lid_col = bpy.data.collections.new("Enclosure_Lid")
    fit_col = bpy.data.collections.new("Internal_Hardware_Fit_Check")
    wire_col = bpy.data.collections.new("Assembly_Wires_And_Solar")
    studio_col = bpy.data.collections.new("Studio")
    for c in (base_col, lid_col, fit_col, wire_col, studio_col):
        scene.collection.children.link(c)

    emats = build_enclosure_materials()
    wmats = build_wire_materials()
    base = create_base_tray(base_col, emats["base"])
    lid = create_lid(lid_col, emats["lid"], emats["accent"])
    plungers = create_button_plungers(lid_col, wmats["btn_blue"], wmats["white"])
    populate_hardware_fit_check(fit_col, wmats)
    add_enclosure_wires_and_probes(wire_col, wmats, lid_obj=lid)

    models_dir = os.path.dirname(SCRIPT_DIR)
    print_dir = os.path.join(models_dir, "print-files")
    os.makedirs(print_dir, exist_ok=True)
    base_stl = os.path.join(print_dir, "soilsense_enclosure_v2_base.stl")
    lid_stl = os.path.join(print_dir, "soilsense_enclosure_v2_lid.stl")
    btn_stl = os.path.join(print_dir, "soilsense_enclosure_v2_buttons.stl")
    _export_stl(base, base_stl, flip_for_print=False)
    _export_stl(lid, lid_stl, flip_for_print=True)
    _export_stl(plungers, btn_stl, flip_for_print=False)
    for p in plungers:
        p.parent = lid

    # Render CLOSED 3/4 view (showing top solar panel, captive buttons, and aligned 0.96" OLED window).
    hero_cam, top_cam = setup_enclosure_studio(scene, studio_col)
    scene.camera = hero_cam
    closed_img = os.path.join(models_dir, "images", "soilsense_enclosure_v2_closed.png")
    scene.render.filepath = closed_img
    bpy.ops.render.render(write_still=True)

    # Render EXPLODED 3/4 view (lid + solar + plungers lifted +58 mm).
    lid.location.z = 0.058
    asm_img = os.path.join(models_dir, "images", "soilsense_enclosure_v2_assembly.png")
    scene.render.filepath = asm_img
    bpy.ops.render.render(write_still=True)

    # Render top-down internal layout with lid hidden.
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

    # Save .blend in CLOSED operational view (lift lid along Z in Blender to inspect internals).
    lid.location.z = 0.0
    scene.camera = hero_cam
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    _configure_viewports(hero_cam)
    blend_path = os.path.join(models_dir, "blend-files", "soilsense_enclosure_v2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    print(f"SAVED: {blend_path} | STLs: base={os.path.getsize(base_stl)}B lid={os.path.getsize(lid_stl)}B btns={os.path.getsize(btn_stl)}B")

if __name__ == "__main__":
    main()
