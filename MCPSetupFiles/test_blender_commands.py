#!/usr/bin/env python3
"""
Test different command formats for Blender MCP server
"""

import socket
import json

def test_command(command_data):
    """Test a command format"""
    host = 'localhost'
    port = 9876
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect((host, port))
            
            # Try different formats
            if isinstance(command_data, dict):
                message = json.dumps(command_data) + '\n'
            else:
                message = command_data + '\n'
                
            s.sendall(message.encode('utf-8'))
            response = s.recv(1024).decode('utf-8')
            return response
            
    except Exception as e:
        return f"Error: {e}"

def main():
    print("🧪 Testing Blender MCP Command Formats")
    print("=" * 50)
    
    # Test different command formats
    test_commands = [
        # Format 1: Simple JSON
        {"action": "create_sphere", "location": [2, 0, 0], "radius": 1.0},
        
        # Format 2: With command field
        {"command": "create_sphere", "location": [2, 0, 0], "radius": 1.0},
        
        # Format 3: Simple string
        "create_sphere",
        
        # Format 4: With method
        {"method": "create_sphere", "params": {"location": [2, 0, 0], "radius": 1.0}},
        
        # Format 5: Help command
        {"command": "help"},
        
        # Format 6: List commands
        {"command": "list"},
        
        # Format 7: Get status
        {"command": "status"},
        
        # Format 8: Simple create
        {"create": "sphere", "x": 2, "y": 0, "z": 0, "radius": 1.0},
    ]
    
    for i, cmd in enumerate(test_commands, 1):
        print(f"\n{i}️⃣ Testing: {cmd}")
        response = test_command(cmd)
        print(f"   Response: {response[:100]}...")
        
        if "error" not in response.lower() and response.strip():
            print(f"   ✅ SUCCESS! This format works!")
            break

if __name__ == "__main__":
    main()
