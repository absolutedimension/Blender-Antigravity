import socket
import json
import time

HOST = '127.0.0.1'
PORT = 9877

def create_folding_hand():
    """
    Connects to Blender MCP and creates the 'Folding_Hand' action.
    This involves:
    1. Capturing the current pose.
    2. Modifying it (Tighter finger curl, chest squeeze).
    3. Adding facial animation (Head Nod, Sharp Eyes).
    4. Saving as Action 'Folding_Hand'.
    """
    
    blender_script = """import bpy
import math

start_frame = 1
end_frame = 200

# Ensure we are in Pose Mode
armature = bpy.data.objects.get("Armature")
if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    # 1. CAPTURE CURRENT POSE
    # CRITICAL FIX: Bake IK/Constraints to FK before capturing
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.visual_transform_apply()
    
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
    bpy.context.scene.frame_set(1)
    
    for b_name in bones_to_anim:
        bone = armature.pose.bones.get(b_name)
        if bone:
            captured_pose[b_name] = bone.rotation_euler.copy()
            if bone.rotation_mode != 'XYZ':
                bone.rotation_mode = 'XYZ'
                captured_pose[b_name] = bone.rotation_euler.copy()
    
    print(f"Captured pose for {len(captured_pose)} bones.")

    print(f"Captured pose for {len(captured_pose)} bones.")

    # 2. NUCLEAR CLEAR (Delete ALL Actions)
    # This ensures no "spread" or "old" animations survive.
    
    if armature.animation_data:
        armature.animation_data_clear() # Clears active action and NLA tracks
        
    for action in list(bpy.data.actions):
        print(f"Deleting Action: {action.name}")
        bpy.data.actions.remove(action)
        
    # Double check to ensure really empty
    if len(bpy.data.actions) > 0:
        print("WARNING: Some actions refused to delete.")
        for action in list(bpy.data.actions):
             bpy.data.actions.remove(action)
             
    print("All previous animations deleted.")
        
    # 3. SET SHAPE KEYS (Sharper Eyes)
    mesh_obj = bpy.data.objects.get("Female_Angled") # Fallback to search if needed
    if not mesh_obj:
        for obj in bpy.data.objects:
            if obj.type == 'MESH' and obj.data.shape_keys:
                mesh_obj = obj
                break
                
    if mesh_obj and mesh_obj.data.shape_keys:
        kb = mesh_obj.data.shape_keys.key_blocks
        if "Eye_Squint" in kb: kb["Eye_Squint"].value = 0.7
        if "Eye_Squint_L" in kb: kb["Eye_Squint_L"].value = 0.7
        if "Eye_Squint_R" in kb: kb["Eye_Squint_R"].value = 0.7
        # Ensure blink is open or natural
        if "Eye_Blink" in kb: kb["Eye_Blink"].value = 0
        
        # Keyframe shape keys if needed, but static setting is fine for now
        # Actually, let's keyframe to be safe
        if "Eye_Squint" in kb: kb["Eye_Squint"].keyframe_insert(data_path="value", frame=1)
        
    # 4. GENERATE FOLDING_HAND ANIMATION
    
    for frame in range(start_frame, end_frame + 1):
        t = (frame - 1) / 200.0 
        
        for b_name, base_rot in captured_pose.items():
            bone = armature.pose.bones.get(b_name)
            if not bone: continue
            
            off_x, off_y, off_z = 0, 0, 0
            
            # --- MODIFICATIONS FOR "FOLDING HAND" (FIXED: NO SPREADING) ---
            
            if b_name == head:
                # NODDING: Sine wave on X (Keep this)
                nod_angle = math.radians(5.0) * math.sin(t * 2 * 2 * math.pi)
                off_x = nod_angle
                
            elif b_name in upperarms:
                # STATIC ADDUCTION (Squeeze chest slightly - Optional)
                # But NO movement to prevent spread
                pass 
                
            elif b_name in forearms:
                # STATIC: Do not move
                pass
                
            elif b_name in hands:
                # STATIC: Do not move
                pass
                
            elif b_name in fingers:
                # CLASPING / MERGING (STATIC HOLD)
                # Curl Fingers (Hold each other)
                
                # Curl Offset (Tighten grip)
                # Assuming Z here based on successful hand animations.
                
                curl_amount = math.radians(25.0) # Tighten by 25 degrees
                direction = -1 if "_L_" in b_name else 1
                
                static_curl = curl_amount * direction
                
                # REMOVED BREATHE to prevent slipping/spreading
                off_z = static_curl

            bone.rotation_euler = (base_rot.x + off_x, base_rot.y + off_y, base_rot.z + off_z)
            bone.keyframe_insert(data_path="rotation_euler", frame=frame)
            
    # NAME THE ACTION
    if armature.animation_data and armature.animation_data.action:
        armature.animation_data.action.name = "Folding_Hand"

    print("Action 'Folding_Hand' Created. (Head Nod, Sharp Eyes, clasped fingers)")
"""

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
            s.connect((HOST, PORT))
            
            command = {
                "type": "execute_code",
                "params": {
                    "code": blender_script
                }
            }
            
            s.sendall((json.dumps(command) + "\n").encode('utf-8'))
            s.shutdown(socket.SHUT_WR)
            
            response = ""
            while True:
                try:
                    chunk = s.recv(4096).decode('utf-8')
                    if not chunk: break
                    response += chunk
                except socket.timeout:
                    break
            
            try:
                res_obj = json.loads(response)
                print(f"Response: {res_obj.get('result', {}).get('result', 'No Output')}")
            except:
                print("Raw Response:", response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_folding_hand()
