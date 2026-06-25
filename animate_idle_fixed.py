import socket
import json
import time
import random

HOST = '127.0.0.1'
PORT = 9877 # Fallback to 9877 as 9876 failed

def create_fixed_idle_animation():
    """
    Connects to Blender MCP, captures Frame 5 pose, and creates 'Folding_Hand_Idle'.
    """
    
    blender_script = """import bpy
import math
import random

start_frame = 1
end_frame = 2000 # ~80 seconds loop

# Ensure we are in Pose Mode
armature = bpy.data.objects.get("Armature")
mesh_obj = bpy.data.objects.get("Female_Angled") 
if not mesh_obj:
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.data.shape_keys:
            mesh_obj = obj
            break

if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    # ---------------------------------------------------------
    # 1. CAPTURE POSE FROM FRAME 5 (USER REQUIREMENT)
    # ---------------------------------------------------------
    print("Moving to Frame 5 to capture pose...")
    bpy.context.scene.frame_set(5)
    bpy.ops.pose.visual_transform_apply() # Ensure what we see is what we get
    
    # Define bones to track
    head = "CC_Base_Head"
    upperarms = ["CC_Base_L_Upperarm", "CC_Base_R_Upperarm"]
    forearms = ["CC_Base_L_Forearm", "CC_Base_R_Forearm"]
    hands = ["CC_Base_L_Hand", "CC_Base_R_Hand"]
    
    fingers = []
    finger_names = ["Thumb", "Index", "Mid", "Ring", "Pinky"]
    for side in ["L", "R"]:
        for f in finger_names:
            for i in [1, 2, 3]:
                fingers.append(f"CC_Base_{side}_{f}{i}")
                
    bones_to_anim = [head] + upperarms + forearms + hands + fingers
    
    captured_pose = {}
    
    for b_name in bones_to_anim:
        bone = armature.pose.bones.get(b_name)
        if bone:
            # We copy the rotation. Location is usually 0 for FK bones but we can capture it if needed.
            # Usually strict FK rigs only Rotate.
            captured_pose[b_name] = bone.rotation_euler.copy()
            if bone.rotation_mode != 'XYZ':
                bone.rotation_mode = 'XYZ'
                captured_pose[b_name] = bone.rotation_euler.copy()
    
    print(f"Captured pose for {len(captured_pose)} bones from Frame 5.")

    # ---------------------------------------------------------
    # 2. CLEAR EXISTING ANIMATIONS (Deleting 1, 2, 3, 4...)
    # ---------------------------------------------------------
    if armature.animation_data:
        armature.animation_data_clear()
        
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)
        
    print("Cleaned previous animations (Deleted keyframes at 1,2..).")

    # ---------------------------------------------------------
    # 3. APPLY BASE POSE AT FRAME 1
    # ---------------------------------------------------------
    bpy.context.scene.frame_set(1)
    
    # Shape Key Helper
    def set_shape_key(name, val, fr):
        if mesh_obj and mesh_obj.data.shape_keys:
            kb = mesh_obj.data.shape_keys.key_blocks
            if name in kb:
                kb[name].value = val
                kb[name].keyframe_insert(data_path="value", frame=fr)
            
            # Mirror for L/R split keys
            if name + "_L" in kb:
                kb[name + "_L"].value = val
                kb[name + "_L"].keyframe_insert(data_path="value", frame=fr)
            if name + "_R" in kb:
                kb[name + "_R"].value = val
                kb[name + "_R"].keyframe_insert(data_path="value", frame=fr)

    # ---------------------------------------------------------
    # 4. GENERATE IDLE LOOP (Frame 1 to 2000)
    # ---------------------------------------------------------
    
    next_blink = 60
    next_nod = 80
    next_smile = 100
    next_sharp = 150
    
    is_nodding = False
    nod_start = 0
    nod_dur = 0
    
    print("Generating idle loop...")
    
    for frame in range(1, end_frame + 1):
        
        # A. APPLY BASE BODY POSE (PERSISTENT)
        for b_name, base_rot in captured_pose.items():
            bone = armature.pose.bones.get(b_name)
            if not bone: continue
            
            off_x, off_y, off_z = 0, 0, 0
            
            # Nodding Logic (Modifies Head X)
            if b_name == head:
                 if is_nodding:
                    params_t = (frame - nod_start) / nod_dur
                    if params_t >= 1.0:
                        is_nodding = False
                    else:
                        nod_offset = math.radians(5.0) * math.sin(params_t * 2 * math.pi)
                        off_x = nod_offset
                 elif frame >= next_nod:
                    if random.random() > 0.3:
                        is_nodding = True
                        nod_start = frame
                        nod_dur = random.randint(20, 40)
                        next_nod = frame + nod_dur + random.randint(100, 300)
                    else:
                        next_nod = frame + 50
                        
            # Apply Rotation
            bone.rotation_euler = (base_rot.x + off_x, base_rot.y + off_y, base_rot.z + off_z)
            bone.keyframe_insert(data_path="rotation_euler", frame=frame)
            
        # B. FACIAL EXPRESSIONS (Shape Keys)
        
        # Reset defaults
        if frame == 1:
             set_shape_key("Eye_Blink", 0, 1)
             set_shape_key("Mouth_Smile", 0, 1)
             set_shape_key("Eye_Squint", 0, 1) # Sharp look

        # BLINK
        if frame >= next_blink:
            mid = frame + 3
            end = frame + 6
            set_shape_key("Eye_Blink", 0, frame)
            set_shape_key("Eye_Blink", 1.0, mid)
            set_shape_key("Eye_Blink", 0, end)
            next_blink = frame + random.randint(40, 150)
            
        # SMILE
        if frame >= next_smile:
             if random.random() > 0.5:
                 dur = random.randint(40, 80)
                 set_shape_key("Mouth_Smile", 0, frame)
                 set_shape_key("Mouth_Smile", 0.6, frame + 10)
                 set_shape_key("Mouth_Smile", 0.6, frame + dur - 10)
                 set_shape_key("Mouth_Smile", 0, frame + dur)
                 next_smile = frame + dur + random.randint(200, 600)
             else:
                 next_smile = frame + 100

        # SHARP LOOK (Squint)
        if frame >= next_sharp:
             if random.random() > 0.6:
                 dur = random.randint(60, 120)
                 set_shape_key("Eye_Squint", 0, frame)
                 set_shape_key("Eye_Squint", 0.7, frame + 15)
                 set_shape_key("Eye_Squint", 0.7, frame + dur - 15)
                 set_shape_key("Eye_Squint", 0, frame + dur)
                 next_sharp = frame + dur + random.randint(300, 800)
             else:
                 next_sharp = frame + 100

    # NAME THE ACTION
    if armature.animation_data and armature.animation_data.action:
        armature.animation_data.action.name = "Folding_Hand_Idle"
        
    print("Action 'Folding_Hand_Idle' Created with Frame 5 Base.")
"""

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(60) # Generous timeout for 2000 frames
            print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
            s.connect((HOST, PORT))
            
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
            
            try:
                res_obj = json.loads(response)
                print(f"Response: {res_obj.get('result', {}).get('result', 'No Output')}")
            except:
                print("Raw Response:", response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_fixed_idle_animation()
