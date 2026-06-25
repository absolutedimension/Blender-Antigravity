import socket
import json
import time

HOST = 'localhost'
PORT = 9877

def inspect_scene():
    blender_script = """
import bpy
import json

data = {}
all_objects = [o.name for o in bpy.data.objects]
data['objects'] = all_objects

meshes_with_shapes = {}
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        if obj.data.shape_keys:
            meshes_with_shapes[obj.name] = [kb.name for kb in obj.data.shape_keys.key_blocks]
        else:
            meshes_with_shapes[obj.name] = "No Shape Keys"

data['meshes_with_shapes'] = meshes_with_shapes

# PRINTING JSON TO STDOUT IS CRITICAL FOR CAPTURE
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
            
            # Receive all data
            response = ""
            while True:
                try:
                    chunk = s.recv(4096).decode('utf-8')
                    if not chunk: break
                    response += chunk
                    if response.endswith("\n"): # Assuming newline delimited
                         pass # Keep reading until socket closes or we assume done? 
                         # Actually for this simple protocol, it might just send one chunk.
                         # But let's verify.
                    break 
                except socket.timeout:
                    break
            
            print(f"Raw Response Length: {len(response)}")
            # print(f"Raw Response: {response}") 

            try:
                res_obj = json.loads(response)
                print("Parsed JSON Response Wrapper.")
                
                # The 'result' field inside contains the stdout string
                inner_result = res_obj.get("result", {}).get("result", "")
                print(f"Inner Result: {inner_result}")
                
            except json.JSONDecodeError:
                print("Failed to parse main response JSON.")
                print(response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_scene()
