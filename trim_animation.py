import socket
import json

HOST = '127.0.0.1'
PORT = 9877 # Assuming 9877 based on previous success

def trim_animation():
    blender_script = """import bpy

print("Starting Cleanup: Keeping only frames 1-5...")

# 1. Process Actions
for action in bpy.data.actions:
    for fcurve in action.fcurves:
        # Collect points to remove to avoid modifying list while iterating
        to_remove = []
        try:
            for kp in fcurve.keyframe_points:
                if kp.co[0] < 1 or kp.co[0] > 5:
                    to_remove.append(kp)
            
            # Remove them
            if to_remove:
                for kp in to_remove:
                    fcurve.keyframe_points.remove(kp)
                # print(f"  Removed {len(to_remove)} points from {fcurve.data_path}")
                
        except Exception as e:
            print(f"  Error processing fcurve: {e}")

    # Force update
    action.frame_range = (1, 5) # Hint to blender?
            
    print(f"Trimmed Action: {action.name} New Range: {action.frame_range}")


    # Force specific check for Folding_Hand_Idle
    target_action = bpy.data.actions.get("Folding_Hand_Idle")
    if target_action:
        print(f"Checking Folding_Hand_Idle specifically...")
        for fcurve in target_action.fcurves:
             to_remove = []
             for kp in fcurve.keyframe_points:
                 if kp.co[0] > 5.01: # Check slightly above 5 float
                     to_remove.append(kp)
             for kp in to_remove:
                 fcurve.keyframe_points.remove(kp)
        target_action.frame_range = (1, 5)
        print(f"Folding_Hand_Idle Range after check: {target_action.frame_range}")
    else:
        print("Folding_Hand_Idle action not found!")

    # Update Scene Range
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 5

print("Cleanup Complete. Timeline limited to 1-5.")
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
    trim_animation()
