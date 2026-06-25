import socket
import json

HOST = 'localhost'
PORT = 9879

def list_all_bones():
    blender_script = """
import bpy
import json

data = {}
armature = bpy.data.objects.get("Armature")
if armature:
    bones = [b.name for b in armature.pose.bones]
    # Case-insensitive filter
    arm_bones = [b for b in bones if "arm" in b.lower() or "shoulder" in b.lower() or "clavicle" in b.lower()]
    data['arm_bones'] = arm_bones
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
            
            try:
                # Find JSON bounds
                start = response.find("JSON_START")
                end = response.find("JSON_END")
                if start != -1 and end != -1:
                    json_str = response[start+len("JSON_START"):end].strip()
                    print(json_str)
                else:
                    # Try direct parse if wrapper
                    res_obj = json.loads(response)
                    print(res_obj.get("result", {}).get("result", ""))
            except:
                print(response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_all_bones()
