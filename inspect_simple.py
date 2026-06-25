import socket
import json

HOST = '127.0.0.1'
PORT = 9877

def check_server():
    print(f"Checking {HOST}:{PORT}...")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect((HOST, PORT))
            
            # Simple print command
            cmd = {
                "type": "execute_code",
                "params": {
                    "code": "print('Server is Alive')"
                }
            }
            s.sendall((json.dumps(cmd) + "\n").encode('utf-8'))
            s.shutdown(socket.SHUT_WR)
            
            response = ""
            while True:
                try:
                    chunk = s.recv(4096).decode('utf-8')
                    if not chunk: break
                    response += chunk
                except socket.timeout:
                    break
            
            print(f"Response: {response}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_server()
