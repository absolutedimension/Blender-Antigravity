import socket
import json
import os

HOST = '127.0.0.1'
PORT = 9877

# Output path
OUTPUT_PATH = "/Users/deepakkumarrai/Documents/Blender-Antigravity/folded_hands.glb"

def export_glb():
    """
    Connects to Blender MCP and exports the scene to GLB.
    """
    
    blender_script = f"""import bpy

filepath = r"{OUTPUT_PATH}"
print(f"Exporting to: {{filepath}}")

# Ensure we are in Object Mode
if bpy.ops.object.mode_set.poll():
    bpy.ops.object.mode_set(mode='OBJECT')

# Select all objects to ensure everything is exported (or rely on export_all logic)
bpy.ops.object.select_all(action='SELECT')

# Export GLB
# Using standard settings for animation export
bpy.ops.export_scene.gltf(
    filepath=filepath,
    export_format='GLB',
    use_selection=True,  # Export selected (all)
    export_animations=True,
    export_frame_range=True, # Utilize the frame range set in the scene
    export_force_sampling=True, # Bake animation
    export_bake_animation=True
)

print("Export Complete.")
"""

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(30) # Increase timeout for export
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
                
            print(f"Check output at: {OUTPUT_PATH}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    export_glb()
