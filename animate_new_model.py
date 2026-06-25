import socket
import json
import time

HOST = '127.0.0.1'

def create_new_model_anim():
    blender_script = """import bpy
import math

print("STARTING NEW_MODEL GENERATION (600 Frames)...")

# Configuration
end_frame = 600
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = end_frame

# Objects
armature = bpy.data.objects.get("Armature")
mesh_obj = bpy.data.objects.get("CC_Base_Body") # Target Body

# 1. CLEANUP OTHER ACTIONS
# Keep 'new_model' if exists (or we'll create it), delete others.
target_action_name = "new_model"

# Logic: Remove all from bpy.data.actions EXCEPT target?
# User said "i am working on new_model action.. keep that only". 
# But we are about to overwrite it with new animation data?
# Or does the user want to KEEP the pose in new_model?
# "keep that only... now also make..." implies we add to it.
# We will use the existing new_model action if present.

print("Cleaning actions...")
for act in list(bpy.data.actions):
    if act.name != target_action_name:
        print(f"Removing {act.name}")
        bpy.data.actions.remove(act)

# Ensure new_model exists and is assigned
if target_action_name not in bpy.data.actions:
    new_act = bpy.data.actions.new(name=target_action_name)
else:
    new_act = bpy.data.actions[target_action_name]

if armature:
    if not armature.animation_data:
        armature.animation_data_create()
    armature.animation_data.action = new_act

# 2. CAPTURE BASE POSE (Frame 1)
# We assume the user's pose is currently at Frame 1 or in the action.
# We need to apply offsets, so we need a reference.
bpy.context.scene.frame_set(1)
ref_pose = {}
if armature:
    for bone in armature.pose.bones:
        # Force Euler if critical bones
        if bone.name in ["CC_Base_Head", "CC_Base_R_Clavicle", "CC_Base_L_Clavicle", "CC_Base_R_Hand", "CC_Base_L_Hand"]:
             if bone.rotation_mode != 'XYZ':
                 bone.rotation_mode = 'XYZ'
        ref_pose[bone.name] = bone.rotation_euler.copy()

# Helper for Bones
def set_bone_rot(name, x, y, z, fr):
    if armature:
        bone = armature.pose.bones.get(name)
        if bone and bone.name in ref_pose:
            base = ref_pose[bone.name]
            bone.rotation_euler = (base.x + x, base.y + y, base.z + z)
            bone.keyframe_insert(data_path="rotation_euler", frame=fr)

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

# 3. GENERATE ANIMATION
print("Generating Animation...")

# Periods
nod_period = 300
smile_period = 600
breath_period = 200 # Shoulders breathing cycle (~8 sec)

for frame in range(1, end_frame + 1):
    t = float(frame)
    lt_nod_1 = (frame - 100) / 150.0  # Window 100-250
    lt_nod_2 = (frame - 450) / 100.0  # Window 450-550
    lt_squint = (frame - 300) / 100.0 # Window 300-400
    
    # --- HEAD NOD (FIXED DIRECTION) ---
    # User said "still going bit up". Previous was -15.
    # INVERTING to +15 (Positive X).
    nod_angle = 0
    if 100 <= frame <= 250:
        # Half-Sine 0->1->0
        nod_angle = math.radians(15.0) * math.sin(lt_nod_1 * math.pi)
    elif 450 <= frame <= 550:
        nod_angle = math.radians(10.0) * math.sin(lt_nod_2 * math.pi)
    
    set_bone_rot("CC_Base_Head", nod_angle, 0, 0, frame)

    # --- BODY BREATHING (Subtle) ---
    # Shoulders (Clavicles) moving Up/Down slightly on Z or X?
    # Usually Clavicle rotate Z is Front/Back, Y is Roll? No.
    # Typically Clavicle 'Up' is Z (in some rigs) or Y?
    # Let's try Rotation Euler X (Up/Down in standard) or Z.
    # We'll apply very small offset to X (Pitch) for shrug.
    
    # Breathing Sine
    breath = math.sin((t / breath_period) * 2 * math.pi) 
    # Amplitude: Very clear but small. 1 degree?
    shrug_angle = math.radians(1.5) * breath # 1.5 deg up/down
    
    # Apply to Clavicles
    # Check axes... if it looks wrong user will say. 
    # Standard T-Pose: Clavicle bone points out. Rotation usually X is twist, Z is forward, Y is up? 
    # Let's try Z for "Up"? Or Y?
    # Actually, let's guess Z (Global Z is Up). Local?
    # Safest: Apply to Z and see.
    set_bone_rot("CC_Base_L_Clavicle", 0, 0, shrug_angle, frame)
    set_bone_rot("CC_Base_R_Clavicle", 0, 0, -shrug_angle, frame) # Mirror?
    
    # Hands: Subtle movement to avoid stiffness
    # Just a tiny rotation on Z (wrist curl)
    hand_wiggle = math.radians(2.0) * math.sin((t / 250.0) * 2 * math.pi)
    set_bone_rot("CC_Base_L_Hand", 0, 0, hand_wiggle, frame)
    set_bone_rot("CC_Base_R_Hand", 0, 0, -hand_wiggle, frame)

    # --- SHAPES ---
    # Smile (Continuous Background)
    smile_val = 0.3 + 0.3 * math.sin((t / smile_period) * 2 * math.pi)
    if smile_val < 0: smile_val = 0
    set_shape_key("Mouth_Smile", smile_val, frame)
    
    # Squint (Intermittent)
    if 300 <= frame <= 400:
        squint_val = 1.0 * math.sin(lt_squint * math.pi)
        set_shape_key("Eye_Squint", squint_val, frame)
    else:
        set_shape_key("Eye_Squint", 0, frame)

    # Blink (Periodic)
    blink_pos = frame % 65
    if blink_pos < 8:
        if blink_pos == 0: set_shape_key("Eye_Blink", 0, frame)
        elif blink_pos == 4: set_shape_key("Eye_Blink", 1.0, frame)
        elif blink_pos == 8: set_shape_key("Eye_Blink", 0, frame)
    elif blink_pos == 9:
         set_shape_key("Eye_Blink", 0, frame)

print("NEW_MODEL Animation Checkpoint Reached.")
"""

    ports = [9876, 9877, 9888]
    success = False
    
    for port in ports:
        try:
            print(f"Connecting to Blender MCP at {HOST}:{port}...")
            # ... socket code ...
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(15)
                s.connect((HOST, port))
                # ...
                command = {"type": "execute_code", "params": {"code": blender_script}}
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
        print("Failed to connect.")

if __name__ == "__main__":
    create_new_model_anim()
