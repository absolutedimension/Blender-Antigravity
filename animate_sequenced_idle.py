import socket
import json
import time
import math

HOST = '127.0.0.1'

def create_sequenced_idle():
    blender_script = """import bpy
import math

print("STARTING SEQUENCED IDLE GENERATION (111 Frames)...")

# Configuration
end_frame = 600 # Extended for VERY slow motion (~25 sec)
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = end_frame

# ... (Previous setup code remains implicitly connected due to replace block efficiency) ...
# Actually need to make sure I don't break the first block. 
# Re-writing the config block first.


armature = bpy.data.objects.get("Armature")
mesh_obj = bpy.data.objects.get("CC_Base_Body") # Explicit Target

if not mesh_obj:
    print("WARNING: CC_Base_Body not found! Searching for fallback...")
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.data.shape_keys:
             # Look for a mesh with 'Mouth_Smile' to be sure
             if "Mouth_Smile" in obj.data.shape_keys.key_blocks:
                 mesh_obj = obj
                 print(f"Fallback Mesh found: {obj.name}")
                 break
else:
    print(f"Targeting Mesh: {mesh_obj.name}")

# 1. Extend Base Pose (Frame 1) to End Frame
if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    # Capture Frame 1
    bpy.context.scene.frame_set(1)
    
    ref_pose = {}
    for bone in armature.pose.bones:
        ref_pose[bone.name] = bone.rotation_euler.copy()

    # Apply base pose to all frames first to ensure stability
    for f in range(1, end_frame + 1):
         for b_name, rot in ref_pose.items():
             bone = armature.pose.bones.get(b_name)
             bone.rotation_euler = rot
             bone.keyframe_insert(data_path="rotation_euler", frame=f)

# Helper for Shape Keys
def set_shape_key(name, val, fr):
    if mesh_obj and mesh_obj.data.shape_keys:
        kb = mesh_obj.data.shape_keys.key_blocks
        if name in kb:
            kb[name].value = val
            kb[name].keyframe_insert(data_path="value", frame=fr)
        if name + "_L" in kb:
            kb[name + "_L"].value = val
            kb[name + "_L"].keyframe_insert(data_path="value", frame=fr)
        if name + "_R" in kb:
            kb[name + "_R"].value = val
            kb[name + "_R"].keyframe_insert(data_path="value", frame=fr)

# Helper for Head Nod
head = "CC_Base_Head"
def set_head_nod(offset_x, fr):
    if armature:
        bone = armature.pose.bones.get(head)
        if bone:
            # FORCE EULER MODE for consistency with this script
            if bone.rotation_mode != 'XYZ':
                bone.rotation_mode = 'XYZ'
                
            if bone.name in ref_pose:
                base = ref_pose[bone.name]
                # If base capture was from Quat mode, base (Euler) might be zero/invalid?
                # Safer: Just apply offset to current or 0?
                # Actually, capturing ref_pose from rotation_euler on a Quat bone gives converted Euler (usually works).
                # But let's trust the relative offset logic.
                bone.rotation_euler = (base.x + offset_x, base.y, base.z)
                bone.keyframe_insert(data_path="rotation_euler", frame=fr)

# 2. HYBRID GENERATION (Intermittent Nod/Squint, Continuous Smile?)
# Total: 600 Frames
# Request: "Head nod not continuous... sharp look sometimes"
# Visibility: High (Amplitude maintained)

print("Applying Intermittent Slow Sequence...")

# Reset Shapes
set_shape_key("Eye_Blink", 0, 1)
set_shape_key("Mouth_Smile", 0, 1)
set_shape_key("Eye_Squint", 0, 1)

# Smile: Let's keep it as a very slow breathing background wave for life
# Period 600 frames (Full loop)
smile_period = 600

for frame in range(1, end_frame + 1):
    t = float(frame)
    
    # --- 1. CONTINUOUS SMILE (Background Life) ---
    # Gentle, always active but varies
    smile_val = 0.3 + 0.3 * math.sin((t / smile_period) * 2 * math.pi)
    if smile_val < 0: smile_val = 0
    set_shape_key("Mouth_Smile", smile_val, frame)
    
    # --- 2. INTERMITTENT HEAD NOD (Specific Windows) ---
    # Window A: 100-250 (150 frames ~ 6 sec) -> One deep nod
    if 100 <= frame <= 250:
        # Local time 0 to 1
        lt = (frame - 100) / 150.0
        # Listening Nod: Neutral -> Down -> Neutral
        # Use Half-Sine (0 to PI) -> 0 -> 1 -> 0
        # Direction: Assumed -X is Down (based on "Up" feedback for +)
        nod_angle = math.radians(-15.0) * math.sin(lt * math.pi)
        set_head_nod(nod_angle, frame)
    # Window B: 450-550 (100 frames) -> Smaller nod
    elif 450 <= frame <= 550:
        lt = (frame - 450) / 100.0
        nod_angle = math.radians(-10.0) * math.sin(lt * math.pi)
        set_head_nod(nod_angle, frame)
    else:
        set_head_nod(0, frame)

    # --- 3. INTERMITTENT SHARP LOOK (Specific Windows) ---
    # Window: 300-400 (100 frames) -> Suspicious look
    if 300 <= frame <= 400:
        # Ramp up/down
        # Simple Parabolic or Sine 0->1->0
        lt = (frame - 300) / 100.0
        # Use sine 0 to PI
        squint_val = 1.0 * math.sin(lt * math.pi)
        set_shape_key("Eye_Squint", squint_val, frame)
    else:
        set_shape_key("Eye_Squint", 0, frame)

    # --- 4. BLINKS (Periodic) ---
    blink_cycle = 65
    blink_pos = frame % blink_cycle
    if blink_pos < 8:
        if blink_pos == 0: set_shape_key("Eye_Blink", 0, frame)
        elif blink_pos == 4: set_shape_key("Eye_Blink", 1.0, frame)
        elif blink_pos == 8: set_shape_key("Eye_Blink", 0, frame)
    elif blink_pos == 9:
         set_shape_key("Eye_Blink", 0, frame)

# Name the action
if armature.animation_data and armature.animation_data.action:
    armature.animation_data.action.name = "Idle_Hybrid_Slow_600"

print("Sequence Applied.")
"""

    ports = [9876, 9877, 9888]
    success = False
    
    for port in ports:
        try:
            print(f"Connecting to Blender MCP at {HOST}:{port}...")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(15)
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
    create_sequenced_idle()
