import socket
import json

HOST = '127.0.0.1'
PORT = 9876 # Updated to match success port

def check_actions():
    blender_script = """import bpy
actions = []
if bpy.data.actions:
    for a in bpy.data.actions:
        actions.append(f"{a.name} (Range: {a.frame_range})")
print(f"Existing Actions: {actions}")
"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            s.connect((HOST, PORT))
            command = {"type": "execute_code", "params": {"code": blender_script}}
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
            
            print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_actions()
