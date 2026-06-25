import socket
import json

HOST = 'localhost'
PORT = 9879

def inspect_scene():
    blender_script = """
import bpy
import json

data = {}

# Inspect Shape Keys
meshes_with_shapes = {}
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        if obj.data.shape_keys:
            # Just get the names, maybe filter for pertinent ones if too many
            keys = [kb.name for kb in obj.data.shape_keys.key_blocks]
            meshes_with_shapes[obj.name] = keys
data['meshes_with_shapes'] = meshes_with_shapes

# Inspect Armature Bones (specifically hands/fingers)
armature = bpy.data.objects.get("Armature")
bones = []
if armature:
    for bone in armature.pose.bones:
        if "Hand" in bone.name or "Thumb" in bone.name or "Index" in bone.name or "Mid" in bone.name:
            bones.append(bone.name)
data['hand_bones'] = bones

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
            
            # Extract JSON from stdout if possible
            try:
                res_obj = json.loads(response)
                valid_output = res_obj.get("result", {}).get("result", "")
                
                # The output might contain the print statements. We need to parse them.
                # However, the MCP architecture typically captures stdout in the result.
                # Let's just print the raw output first to see what we get.
                print(valid_output)
            except:
                print("Raw Response:", response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_scene()
