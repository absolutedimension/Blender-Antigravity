#!/usr/bin/env python3
"""
Direct script to create a sphere in Blender
This script connects directly to Blender and creates a sphere
"""

import socket
import json
import time

def create_sphere_via_mcp():
    """Create a sphere by sending commands to the MCP server"""
    
    # MCP server details
    host = 'localhost'
    port = 9876
    
    try:
        # Create socket connection
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)  # 10 second timeout
            print(f"Connecting to MCP server at {host}:{port}...")
            s.connect((host, port))
            print("✅ Connected to MCP server!")
            
            # Prepare the JSON-RPC request
            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "create_sphere",
                    "arguments": {
                        "location": [2, 0, 0],
                        "radius": 1.0
                    }
                }
            }
            
            # Send the request
            message = json.dumps(request) + '\n'
            s.sendall(message.encode('utf-8'))
            print("📤 Sent sphere creation request...")
            
            # Receive response
            response = s.recv(4096).decode('utf-8')
            print(f"📥 Received response: {response}")
            
            # Parse and display result
            try:
                result = json.loads(response)
                if 'result' in result:
                    print("✅ Sphere created successfully!")
                    print(f"Result: {result['result']}")
                elif 'error' in result:
                    print(f"❌ Error: {result['error']}")
                else:
                    print(f"Response: {result}")
            except json.JSONDecodeError:
                print(f"Raw response: {response}")
                
    except socket.timeout:
        print("❌ Connection timeout - MCP server might not be responding")
    except ConnectionRefused:
        print("❌ Connection refused - MCP server might not be running")
    except Exception as e:
        print(f"❌ Error: {e}")

def create_sphere_via_blender_api():
    """Alternative: Create sphere using Blender's Python API directly"""
    print("\n🔄 Trying alternative approach...")
    
    # This would require running within Blender's Python environment
    # For now, we'll just show what the command would be
    blender_command = """
import bpy

# Clear existing mesh objects (optional)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False, confirm=False)

# Create a sphere
bpy.ops.mesh.primitive_uv_sphere_add(
    location=(2, 0, 0),
    radius=1.0
)

# Get the created sphere
sphere = bpy.context.active_object
sphere.name = "MCP_Sphere"

print(f"✅ Created sphere: {sphere.name}")
print(f"Location: {sphere.location}")
print(f"Radius: {sphere.dimensions.x / 2}")
"""
    
    print("To create a sphere directly in Blender, run this in Blender's Python console:")
    print("=" * 60)
    print(blender_command)
    print("=" * 60)

if __name__ == "__main__":
    print("🎯 Creating Sphere in Blender via MCP Server")
    print("=" * 50)
    
    create_sphere_via_mcp()
    create_sphere_via_blender_api()
