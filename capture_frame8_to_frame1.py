import socket
import json
import time

HOST = '127.0.0.1'
PORT = 9888 # From Screenshot

def capture_frame8():
    blender_script = """import bpy

print("STARTING FRAME 8 CAPTURE...")

# 1. Go to Frame 8
bpy.context.scene.frame_set(8)

# 2. Capture Pose (Armature)
armature = bpy.data.objects.get("Armature")
captured_pose = {}

if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    # Apply visual transform to ensure we get the final result of constraints/IK
    bpy.ops.pose.visual_transform_apply() 
    
    for bone in armature.pose.bones:
        # Capture Rotation (Euler/Quat/Axis) and Location if needed
        # We'll stick to rotation and location to be safe for this snapshot
        captured_pose[bone.name] = {
            "rotation_euler": bone.rotation_euler.copy(),
            "rotation_quaternion": bone.rotation_quaternion.copy(),
            "location": bone.location.copy(),
            "scale": bone.scale.copy(),
            "rotation_mode": bone.rotation_mode
        }
    print(f"Captured {len(captured_pose)} bones from Frame 8.")

# 3. Capture Shape Keys (Mesh)
mesh_obj = None
for obj in bpy.data.objects:
    if obj.type == 'MESH' and obj.data.shape_keys:
        mesh_obj = obj
        break
        
captured_shapes = {}
if mesh_obj:
    for kb in mesh_obj.data.shape_keys.key_blocks:
        captured_shapes[kb.name] = kb.value
    print(f"Captured {len(captured_shapes)} shape keys.")

# 4. NUCLEAR CLEAR
if armature and armature.animation_data:
    armature.animation_data_clear()
if mesh_obj and mesh_obj.animation_data:
    mesh_obj.animation_data_clear()
if bpy.context.scene.animation_data:
    bpy.context.scene.animation_data_clear()
    
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)

print("Cleared all old animations.")

# 5. Apply to Frame 1
bpy.context.scene.frame_set(1)

# Apply Bones
if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    for b_name, data in captured_pose.items():
        bone = armature.pose.bones.get(b_name)
        if bone:
            bone.rotation_mode = data["rotation_mode"]
            if bone.rotation_mode == 'QUATERNION':
                bone.rotation_quaternion = data["rotation_quaternion"]
            elif bone.rotation_mode == 'AXIS_ANGLE':
                 pass # Skip complex for now
            else:
                bone.rotation_euler = data["rotation_euler"]
            
            bone.location = data["location"]
            bone.scale = data["scale"]
            
            # Insert Keyframe at Frame 1
            bone.keyframe_insert(data_path="rotation_euler", frame=1)
            bone.keyframe_insert(data_path="location", frame=1)
            # Quats if needed
            if bone.rotation_mode == 'QUATERNION':
                bone.keyframe_insert(data_path="rotation_quaternion", frame=1)

# Apply Shapes
if mesh_obj:
    for name, val in captured_shapes.items():
        if name in mesh_obj.data.shape_keys.key_blocks:
            kb = mesh_obj.data.shape_keys.key_blocks[name]
            kb.value = val
            kb.keyframe_insert(data_path="value", frame=1)

# Set Range
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 1

print("Applied Frame 8 pose to Frame 1. Timeline set to 1-1.")
"""

    ports = [9876, 9877, 9888]
    success = False
    
    for port in ports:
        try:
            print(f"Connecting to Blender MCP at {HOST}:{port}...")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(10)
                s.connect((HOST, port))
                
                command = {
                    "type": "execute_code",
                    "params": {
                        "code": blender_script
                    }
                }
                
                msg = json.dumps(command) + "\n"
                s.sendall(msg.encode('utf-8'))
                
                response = ""
                try:
                    while True:
                        chunk = s.recv(4096).decode('utf-8')
                        if not chunk: break
                        response += chunk
                        if response.strip().endswith("}"):
                             break
                except socket.timeout:
                    print("Socket timed out.")
                
                print(f"Response from {port}: {response}")
                success = True
                break
        except ConnectionRefusedError:
            print(f"Port {port} refused.")
        except Exception as e:
            print(f"Error on {port}: {e}")
            
    if not success:
        print("Failed to connect to any port.")

if __name__ == "__main__":
    capture_frame8()
