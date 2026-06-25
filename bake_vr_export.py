#!/usr/bin/env python3
"""
Bake TrigunAI Logo Intro animation and export as GLB for VR assets.
"""

import socket
import json
import time

HOST = 'localhost'
PORT = 9876
TIMEOUT = 60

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
            print(f"   Done. {response[:300]}")
            return response
    except Exception as e:
        print(f"   ERROR: {e}")
        return None


# Step 1: Convert text objects to meshes (required for GLB export)
step1 = r"""
import bpy

# Convert all text/curve objects to mesh for export compatibility
for obj in list(bpy.data.objects):
    if obj.type in ('FONT', 'CURVE'):
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.convert(target='MESH')
        obj.select_set(False)
        print(f"Converted {obj.name} to mesh")

print("Step 1: Text objects converted to meshes")
"""

# Step 2: Bake all animations (object transforms)
step2 = r"""
import bpy

scene = bpy.context.scene
frame_start = scene.frame_start
frame_end = scene.frame_end

# Select all animated objects (exclude emitters used only for particles)
animated_objects = []
for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        animated_objects.append(obj)

# Bake each animated object
for obj in animated_objects:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

bpy.ops.object.select_all(action='DESELECT')
for obj in animated_objects:
    obj.select_set(True)

if animated_objects:
    bpy.context.view_layer.objects.active = animated_objects[0]
    bpy.ops.nla.bake(
        frame_start=frame_start,
        frame_end=frame_end,
        only_selected=True,
        visual_keying=True,
        clear_constraints=False,
        use_current_action=True,
        bake_types={'OBJECT'}
    )

bpy.ops.object.select_all(action='DESELECT')
print(f"Step 2: Baked {len(animated_objects)} object animations (frames {frame_start}-{frame_end})")
"""

# Step 3: Export as GLB (VR-ready format)
step3 = r"""
import bpy
import os

output_dir = bpy.path.abspath("//")
if not output_dir or output_dir == "":
    output_dir = "/Users/deepakkumarrai/Documents/Blender-Antigravity/"

filepath_glb = os.path.join(output_dir, "TrigunAI_Intro_VR.glb")

# Export GLB with animations
bpy.ops.export_scene.gltf(
    filepath=filepath_glb,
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

file_size = os.path.getsize(filepath_glb) / (1024 * 1024)
print(f"Step 3: Exported to {filepath_glb} ({file_size:.1f} MB)")
"""

# Step 4: Also export FBX as alternative VR format
step4 = r"""
import bpy
import os

output_dir = bpy.path.abspath("//")
if not output_dir or output_dir == "":
    output_dir = "/Users/deepakkumarrai/Documents/Blender-Antigravity/"

filepath_fbx = os.path.join(output_dir, "TrigunAI_Intro_VR.fbx")

bpy.ops.export_scene.fbx(
    filepath=filepath_fbx,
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

file_size = os.path.getsize(filepath_fbx) / (1024 * 1024)
print(f"Step 4: Exported to {filepath_fbx} ({file_size:.1f} MB)")
"""

if __name__ == "__main__":
    print("="*50)
    print("  Baking & Exporting TrigunAI Intro for VR")
    print("="*50)

    steps = [
        (step1, "Converting text to meshes"),
        (step2, "Baking all animations"),
        (step3, "Exporting GLB (Draco compressed, VR-ready)"),
        (step4, "Exporting FBX (Unity/Unreal compatible)"),
    ]

    for code, desc in steps:
        send_command(code, desc)
        time.sleep(1)

    print("\n" + "="*50)
    print("  EXPORT COMPLETE!")
    print("  Files:")
    print("  - TrigunAI_Intro_VR.glb  (Meta Quest / WebXR)")
    print("  - TrigunAI_Intro_VR.fbx  (Unity / Unreal)")
    print("="*50)
