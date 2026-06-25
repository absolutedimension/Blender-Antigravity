import requests
import json
import threading
import time

BASE_URL = "http://localhost:9876"
SSE_URL = f"{BASE_URL}/sse"
POST_URL = f"{BASE_URL}/messages"

def listen_for_sse(session_event):
    print(f"Connecting to {SSE_URL}...")
    try:
        with requests.get(SSE_URL, stream=True) as response:
            for line in response.iter_lines():
                if line:
                    decoded_line = line.decode('utf-8')
                    if decoded_line.startswith("event: endpoint"):
                        # Next line should be data
                        continue
                    if decoded_line.startswith("data:"):
                        data_content = decoded_line[5:].strip()
                        print(f"Received SSE Data: {data_content}")
                        # If it's the initial endpoint event (though usually that's just the path)
                        # Actually, standard MCP SSE returns the POST endpoint in the first event.
                        # Let's see what we get.
                        if data_content.startswith("/"):
                             # It's likely the relative path for messages
                             global POST_URL
                             POST_URL = f"{BASE_URL}{data_content}"
                             print(f"Updated POST URL to: {POST_URL}")
                             session_event.set()
                        else:
                             # It might be a JSON-RPC message
                             try:
                                 msg = json.loads(data_content)
                                 if "result" in msg:
                                     print("Result received:")
                                     print(json.dumps(msg, indent=2))
                             except:
                                 pass
    except Exception as e:
        print(f"SSE Error: {e}")

# Start SSE listener in a thread
session_event = threading.Event()
t = threading.Thread(target=listen_for_sse, args=(session_event,))
t.daemon = True
t.start()

# Wait for session to be established (endpoint received)
print("Waiting for session...")
if session_event.wait(timeout=5):
    print("Session established.")
else:
    print("Timeout waiting for session endpoint. Trying default...")

# Initialize
init_msg = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "discovery-script", "version": "1.0"}
    }
}

print(f"Sending initialize to {POST_URL}...")
res = requests.post(POST_URL, json=init_msg)
print(f"Initialize status: {res.status_code}")

# List Tools
list_tools_msg = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}

print("Listing tools...")
res = requests.post(POST_URL, json=list_tools_msg)
print(f"List tools status: {res.status_code}")
# The result will come via SSE, so we wait a bit
time.sleep(2)
