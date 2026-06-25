import socket
import json

HOST = '127.0.0.1'
PORT = 9876 # User specified, will fallback if needed

def clean_all_actions():
    blender_script = """import bpy

print("STARTING NUCLEAR CLEANUP...")

# 1. Clear Animation Data from Objects
for obj in bpy.data.objects:
    if obj.animation_data:
        obj.animation_data_clear()

# 2. Clear Animation Data from Scene
if bpy.context.scene.animation_data:
    bpy.context.scene.animation_data_clear()

# 3. Remove All Actions
# We iterate on a copy of the keys to avoid modification issues
for action in list(bpy.data.actions):
    print(f"Removing Action: {action.name}")
    bpy.data.actions.remove(action)
    
# 4. Double Check (Stashed actions can be stubborn)
if len(bpy.data.actions) > 0:
    for action in list(bpy.data.actions):
        bpy.data.actions.remove(action)

# 5. Reset Timeline
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 250
bpy.context.scene.frame_set(1)

print(f"Cleanup Complete. Remaining Actions: {len(bpy.data.actions)}")
"""

    ports_to_try = [9876, 9877]
    
    for port in ports_to_try:
        try:
            print(f"Connecting to Blender MCP at {HOST}:{port}...")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(5)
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
                    print("Socket timed out waiting for response.")
                
                print(f"Response from {port}: {response}")
                break # Success, stop trying ports
                
        except ConnectionRefusedError:
            print(f"Connection refused on port {port}.")
        except Exception as e:
            print(f"Error on port {port}: {e}")

if __name__ == "__main__":
    clean_all_actions()
