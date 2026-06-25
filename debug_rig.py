import socket
import json

HOST = 'localhost'
PORT = 9879

def debug_rig():
    blender_script = """
import bpy
import json

data = {}
armature = bpy.data.objects.get("Armature")
if armature:
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='POSE')
    
    bones_to_check = ["CC_Base_L_Arm", "CC_Base_L_Forearm", "CC_Base_L_Hand"]
    
    bone_data = {}
    for b_name in bones_to_check:
        bone = armature.pose.bones.get(b_name)
        if bone:
            info = {
                "rotation_mode": bone.rotation_mode,
                "constraints": []
            }
            for c in bone.constraints:
                info["constraints"].append({
                    "name": c.name,
                    "type": c.type,
                    "mute": c.mute,
                    "influence": c.influence if hasattr(c, 'influence') else None
                })
            bone_data[b_name] = info
    
    data['bones'] = bone_data
    data['animation_data'] = bool(armature.animation_data)
    if armature.animation_data:
        data['action_name'] = armature.animation_data.action.name if armature.animation_data.action else "None"
        
else:
    data['error'] = "Armature not found"

print("JSON_START")
print(json.dumps(data, indent=2))
print("JSON_END")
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
            
            response = ""
            while True:
                try:
                    chunk = s.recv(4096).decode('utf-8')
                    if not chunk: break
                    response += chunk
                except socket.timeout:
                    break
            
            # Try to grab JSON
            try:
                res_obj = json.loads(response)
                print(res_obj.get("result", {}).get("result", ""))
            except:
                print(response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_rig()
