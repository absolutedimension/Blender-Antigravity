#!/usr/bin/env python3
"""
Create a sphere using the correct BlenderMCP command format
"""

import socket
import json

def create_sphere_with_blender_mcp():
    """Create a sphere using the correct BlenderMCP protocol"""
    
    host = 'localhost'
    port = 9876
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"🔌 Connecting to BlenderMCP server at {host}:{port}...")
            s.connect((host, port))
            print("✅ Connected!")
            
            # Try different command types that might create a sphere
            commands_to_try = [
                # Try using execute_code to run Blender Python code
                {
                    "type": "execute_code",
                    "params": {
                        "code": """
import bpy

# Create a sphere
bpy.ops.mesh.primitive_uv_sphere_add(
    location=(2, 0, 0),
    radius=1.0
)

# Get the created sphere
sphere = bpy.context.active_object
sphere.name = "MCP_Sphere"

# Create a red material
mat = bpy.data.materials.new(name="Red_Material")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs['Base Color'].default_value = (1, 0, 0, 1)  # Red

# Apply material to sphere
if sphere.data.materials:
    sphere.data.materials[0] = mat
else:
    sphere.data.materials.append(mat)

print(f"✅ Created red sphere: {sphere.name} at {sphere.location}")
"""
                    }
                },
                # Try get_scene_info first to test connection
                {
                    "type": "get_scene_info",
                    "params": {}
                }
            ]
            
            for i, command in enumerate(commands_to_try, 1):
                print(f"\n{i}️⃣ Trying command: {command['type']}")
                
                # Send the command
                message = json.dumps(command) + '\n'
                s.sendall(message.encode('utf-8'))
                print(f"📤 Sent: {command['type']}")
                
                # Get response
                response = s.recv(4096).decode('utf-8')
                print(f"📥 Received: {len(response)} bytes")
                
                try:
                    result = json.loads(response)
                    print(f"✅ Response: {result}")
                    
                    if result.get("status") == "success":
                        print("🎉 SUCCESS! Command executed successfully!")
                        if command['type'] == 'execute_code':
                            print("🔴 A red sphere should now appear in your Blender viewport!")
                        break
                    else:
                        print(f"❌ Command failed: {result.get('message', 'Unknown error')}")
                        
                except json.JSONDecodeError:
                    print(f"Raw response: {response}")
                    
                print("-" * 50)
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🎯 Creating Sphere with Correct BlenderMCP Protocol")
    print("=" * 60)
    create_sphere_with_blender_mcp()
