#!/usr/bin/env python3
"""
Remove the default cube from Blender scene
"""

import socket
import json

def remove_cube_from_blender():
    """Remove the default cube using BlenderMCP"""
    
    host = 'localhost'
    port = 9876
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"🔌 Connecting to BlenderMCP server at {host}:{port}...")
            s.connect((host, port))
            print("✅ Connected!")
            
            # Command to remove the cube
            command = {
                "type": "execute_code",
                "params": {
                    "code": """
import bpy

# Find and select the cube
cube = bpy.data.objects.get("Cube")
if cube:
    # Make sure no other objects are selected
    bpy.ops.object.select_all(action='DESELECT')
    
    # Select the cube
    cube.select_set(True)
    
    # Make it the active object
    bpy.context.view_layer.objects.active = cube
    
    # Delete the cube
    bpy.ops.object.delete(use_global=False)
    
    print(f"✅ Successfully removed cube: {cube.name}")
else:
    print("ℹ️ No cube found in the scene")

# Also remove the default light if it exists
light = bpy.data.objects.get("Light")
if light:
    bpy.ops.object.select_all(action='DESELECT')
    light.select_set(True)
    bpy.context.view_layer.objects.active = light
    bpy.ops.object.delete(use_global=False)
    print(f"✅ Also removed default light: {light.name}")

# Show what objects remain in the scene
remaining_objects = [obj.name for obj in bpy.data.objects]
print(f"📋 Remaining objects in scene: {remaining_objects}")
"""
                }
            }
            
            print(f"🗑️ Removing default cube...")
            
            # Send the command
            message = json.dumps(command) + '\n'
            s.sendall(message.encode('utf-8'))
            print(f"📤 Sent: remove_cube command")
            
            # Get response
            response = s.recv(4096).decode('utf-8')
            print(f"📥 Received: {len(response)} bytes")
            
            try:
                result = json.loads(response)
                print(f"✅ Response: {result}")
                
                if result.get("status") == "success":
                    print("🎉 SUCCESS! Cube removed successfully!")
                    print("🔴 Your scene should now only have the red sphere!")
                else:
                    print(f"❌ Command failed: {result.get('message', 'Unknown error')}")
                    
            except json.JSONDecodeError:
                print(f"Raw response: {response}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🗑️ Removing Default Cube from Blender Scene")
    print("=" * 50)
    remove_cube_from_blender()
