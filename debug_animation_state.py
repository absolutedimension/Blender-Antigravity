import socket
import json

HOST = '127.0.0.1'
PORT = 9876

def debug_state():
    blender_script = """import bpy

print("DEBUGGING ANIMATION STATE...")

# 1. Check Armature
armature = bpy.data.objects.get("Armature")
if armature:
    print(f"Armature: {armature.name}")
    if armature.animation_data and armature.animation_data.action:
        print(f"  Action: {armature.animation_data.action.name}")
        print(f"  Range: {armature.animation_data.action.frame_range}")
        # Check Head Bone
        head = armature.pose.bones.get("CC_Base_Head")
        if head:
             # Check if fcurves exist for head
             fcurves = [fc for fc in armature.animation_data.action.fcurves if "CC_Base_Head" in fc.data_path]
             print(f"  Head FCurves: {len(fcurves)}")
    else:
        print("  No Action assigned to Armature!")

# 2. Check Meshes (Especially Body)
print("Checking Meshes...")
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        has_shape_keys = obj.data.shape_keys is not None
        action_name = "None"
        if obj.animation_data and obj.animation_data.action:
            action_name = f"{obj.animation_data.action.name} ({obj.animation_data.action.frame_range})"
        
        # Check Shape Key Animation Data specifically
        shape_action = "None"
        if has_shape_keys and obj.data.shape_keys.animation_data and obj.data.shape_keys.animation_data.action:
             shape_action = f"{obj.data.shape_keys.animation_data.action.name} ({obj.data.shape_keys.animation_data.action.frame_range})"

        print(f"Mesh: {obj.name} | ObjectAction: {action_name} | KeyAction: {shape_action}")
        
        # If this is CC_Base_Body, check for specific keys
        if "Body" in obj.name and obj.data.shape_keys:
             point_fc = 0
             if obj.animation_data and obj.animation_data.action:
                 point_fc = len([fc for fc in obj.animation_data.action.fcurves if "key_blocks" in fc.data_path])
             print(f"  -> Shape Key FCurves: {point_fc}")

"""

    try:
        print(f"Connecting to Blender MCP at {HOST}:{PORT}...")
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            s.connect((HOST, PORT))
            command = {"type": "execute_code", "params": {"code": blender_script}}
            msg = json.dumps(command) + "\n"
            s.sendall(msg.encode('utf-8'))
            
            response = ""
            while True:
                chunk = s.recv(4096).decode('utf-8')
                if not chunk: break
                response += chunk
                if response.strip().endswith("}"):
                        break
            
            print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_state()
