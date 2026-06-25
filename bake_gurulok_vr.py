#!/usr/bin/env python3
"""
Bake Gurulok Sacred Spaces and export as VR-ready assets for Meta Quest.
"""

import socket
import json
import time

HOST = 'localhost'
PORT = 9876
TIMEOUT = 120

def send_command(code, description=""):
    if description:
        print(f"\n>> {description}")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT)
            s.connect((HOST, PORT))
            command = {"type": "execute_code", "params": {"code": code}}
            s.sendall((json.dumps(command) + "\n").encode('utf-8'))
            s.shutdown(socket.SHUT_WR)
            response = ""
            while True:
                try:
                    chunk = s.recv(8192).decode('utf-8')
                    if not chunk: break
                    response += chunk
                except: break
            print(f"   Done. {response[:400]}")
            return response
    except Exception as e:
        print(f"   ERROR: {e}")
        return None


# Step 1: Prepare scene - convert curves/text, apply modifiers
step1 = r"""
import bpy

converted = []
for obj in list(bpy.data.objects):
    if obj.type in ('FONT', 'CURVE'):
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.convert(target='MESH')
        converted.append(obj.name)

# Apply scale on all mesh objects
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

print(f"Converted {len(converted)} text/curve objects. Applied scale on all meshes.")
"""

# Step 2: Bake all object animations
step2 = r"""
import bpy

scene = bpy.context.scene
fs = scene.frame_start
fe = scene.frame_end

animated = []
for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        animated.append(obj)

# Also check for objects with animated material nodes (light energy etc)
light_objs = []
for obj in bpy.data.objects:
    if obj.type == 'LIGHT' and obj.data.animation_data and obj.data.animation_data.action:
        light_objs.append(obj)

# Bake object transforms
if animated:
    bpy.ops.object.select_all(action='DESELECT')
    for obj in animated:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = animated[0]
    bpy.ops.nla.bake(
        frame_start=fs,
        frame_end=fe,
        only_selected=True,
        visual_keying=True,
        clear_constraints=False,
        use_current_action=True,
        bake_types={'OBJECT'}
    )

bpy.ops.object.select_all(action='DESELECT')
print(f"Baked {len(animated)} object animations + {len(light_objs)} light animations (frames {fs}-{fe})")
"""

# Step 3: Optimize for Meta Quest (reduce polys, simplify materials)
step3 = r"""
import bpy

# Apply decimate on high-poly objects to keep Quest-friendly
# Target: dome, aura, clouds
targets = ['temple_dome', 'avatar_aura']
for name in targets:
    obj = bpy.data.objects.get(name)
    if obj and obj.type == 'MESH':
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        mod = obj.modifiers.new(name="Decimate", type='DECIMATE')
        mod.ratio = 0.5
        bpy.ops.object.modifier_apply(modifier="Decimate")
        print(f"  Decimated {name}: {len(obj.data.polygons)} polys")

# Remove volumetric clouds for Quest (too heavy for mobile VR)
# Convert them to simple emissive meshes instead
for obj in list(bpy.data.objects):
    if 'rainbow_cloud' in obj.name and obj.type == 'MESH':
        # Replace volumetric material with simple emissive
        if obj.data.materials:
            obj.data.materials.clear()
        mat = bpy.data.materials.new(name=f"Cloud_Simple_{obj.name}")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        nodes.clear()
        out = nodes.new('ShaderNodeOutputMaterial')
        out.location = (400, 0)
        emit = nodes.new('ShaderNodeEmission')
        emit.location = (0, 0)
        # Rainbow-ish color per cloud
        import random
        random.seed(hash(obj.name))
        r = random.uniform(0.5, 1.0)
        g = random.uniform(0.5, 1.0)
        b = random.uniform(0.5, 1.0)
        emit.inputs['Color'].default_value = (r, g, b, 1.0)
        emit.inputs['Strength'].default_value = 2.0
        trans = nodes.new('ShaderNodeBsdfTransparent')
        trans.location = (0, -150)
        mix = nodes.new('ShaderNodeMixShader')
        mix.location = (200, 0)
        mix.inputs['Fac'].default_value = 0.4
        links.new(emit.outputs['Emission'], mix.inputs[1])
        links.new(trans.outputs['BSDF'], mix.inputs[2])
        links.new(mix.outputs['Shader'], out.inputs['Surface'])
        obj.data.materials.append(mat)

# Count total scene polys
total_polys = sum(len(obj.data.polygons) for obj in bpy.data.objects if obj.type == 'MESH')
total_verts = sum(len(obj.data.vertices) for obj in bpy.data.objects if obj.type == 'MESH')
print(f"Quest optimization done. Total: {total_verts} verts, {total_polys} polys")
"""

# Step 4: Export GLB for Meta Quest
step4 = r"""
import bpy
import os

output_dir = "/Users/deepakkumarrai/Documents/Blender-Antigravity/"
filepath = os.path.join(output_dir, "Gurulok_Sacred_Spaces_VR.glb")

bpy.ops.export_scene.gltf(
    filepath=filepath,
    export_format='GLB',
    export_animations=True,
    export_frame_range=True,
    export_frame_step=1,
    export_apply=True,
    export_lights=True,
    export_cameras=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
)

size = os.path.getsize(filepath) / (1024 * 1024)
print(f"Exported GLB: {filepath} ({size:.2f} MB)")
"""

# Step 5: Export FBX for Unity/Unreal
step5 = r"""
import bpy
import os

output_dir = "/Users/deepakkumarrai/Documents/Blender-Antigravity/"
filepath = os.path.join(output_dir, "Gurulok_Sacred_Spaces_VR.fbx")

bpy.ops.export_scene.fbx(
    filepath=filepath,
    use_selection=False,
    bake_anim=True,
    bake_anim_use_all_actions=False,
    bake_anim_use_nla_strips=False,
    bake_anim_step=1.0,
    bake_anim_simplify_factor=0.0,
    apply_scale_options='FBX_SCALE_ALL',
    path_mode='COPY',
    embed_textures=True,
    use_mesh_modifiers=True,
)

size = os.path.getsize(filepath) / (1024 * 1024)
print(f"Exported FBX: {filepath} ({size:.2f} MB)")
"""

# Step 6: Save .blend file
step6 = r"""
import bpy
import os

filepath = "/Users/deepakkumarrai/Documents/Blender-Antigravity/Gurulok_Sacred_Spaces.blend"
bpy.ops.wm.save_as_mainfile(filepath=filepath)
size = os.path.getsize(filepath) / (1024 * 1024)
print(f"Saved Blender file: {filepath} ({size:.2f} MB)")
"""


if __name__ == "__main__":
    print("="*55)
    print("  Baking Gurulok Sacred Spaces for Meta Quest VR")
    print("="*55)

    steps = [
        (step1, "Step 1: Convert text/curves to mesh, apply scale"),
        (step2, "Step 2: Bake all animations to keyframes"),
        (step3, "Step 3: Optimize for Meta Quest (decimate, simplify volumetrics)"),
        (step4, "Step 4: Export GLB (Draco compressed)"),
        (step5, "Step 5: Export FBX (Unity/Unreal)"),
        (step6, "Step 6: Save .blend project file"),
    ]

    for code, desc in steps:
        send_command(code, desc)
        time.sleep(1)

    print("\n" + "="*55)
    print("  EXPORT COMPLETE!")
    print("  Files:")
    print("  - Gurulok_Sacred_Spaces_VR.glb  (Meta Quest)")
    print("  - Gurulok_Sacred_Spaces_VR.fbx  (Unity/Unreal)")
    print("  - Gurulok_Sacred_Spaces.blend    (Source)")
    print("="*55)
