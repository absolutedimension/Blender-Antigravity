import socket
import json

HOST = 'localhost'
PORT = 9876

def test_connection():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            print(f"Connecting to {HOST}:{PORT}...")
            s.connect((HOST, PORT))
            print("Connected.")
            
            # Test command: Print to Blender console
            code = "print('Hello from Antigravity Agent!'); bpy.context.window_manager.clipboard = 'Connection Successful'"
            command = {
                "type": "execute_code",
                "params": {
                    "code": code
                }
            }
            
            msg = json.dumps(command) + "\n"
            s.sendall(msg.encode('utf-8'))
            print("Sent execute_code command.")
            
            response = s.recv(4096).decode('utf-8')
            print(f"Received: {response}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_connection()
