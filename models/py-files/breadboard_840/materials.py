# PBR material definitions for the 840-pin breadboard model.
import bpy

def _make_pbr(name, color, roughness=0.4, metallic=0.0, coat=0.0, spec_level=0.5, vp_color=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*(vp_color or color), 1.0)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec_level
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.3
    return mat

def build_materials():
    # Create and return the material dictionary keyed by role.
    return {
        "body": _make_pbr("BB_Body_ABS", (0.76, 0.74, 0.69), roughness=0.42, coat=0.08, spec_level=0.45, vp_color=(0.92, 0.91, 0.88)),
        "groove": _make_pbr("BB_Groove", (0.66, 0.64, 0.60), roughness=0.55, spec_level=0.3, vp_color=(0.80, 0.79, 0.76)),
        "hole_wall": _make_pbr("BB_Hole_Wall", (0.04, 0.04, 0.045), roughness=0.75, spec_level=0.2, vp_color=(0.10, 0.11, 0.12)),
        "metal_clip": _make_pbr("BB_Metal_Clip", (0.28, 0.30, 0.33), roughness=0.38, metallic=0.90, vp_color=(0.24, 0.26, 0.28)),
        "foam": _make_pbr("BB_Foam_Pad", (0.12, 0.12, 0.13), roughness=0.88),
        "liner": _make_pbr("BB_Backing_Liner", (0.72, 0.67, 0.48), roughness=0.65),
        "ink_red": _make_pbr("BB_Ink_Red", (0.58, 0.015, 0.02), roughness=0.38, spec_level=0.18, vp_color=(0.82, 0.12, 0.12)),
        "ink_blue": _make_pbr("BB_Ink_Blue", (0.01, 0.11, 0.52), roughness=0.38, spec_level=0.18, vp_color=(0.10, 0.34, 0.82)),
        "ink_black": _make_pbr("BB_Ink_Black", (0.015, 0.015, 0.02), roughness=0.42, spec_level=0.12, vp_color=(0.08, 0.09, 0.10)),
    }
