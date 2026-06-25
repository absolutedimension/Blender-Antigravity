#!/usr/bin/env python3
"""
Remove the default cube from Blender scene - Version 2
"""

import socket
import json

def remove_cube_from_blender_v2():
    """Remove the default cube using a safer approach"""
    
    host = 'localhost'
    port = 9876
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            print(f"🔌 Connecting to BlenderMCP server at {host}:{port}...")
            s.connect((host, port))
            print("✅ Connected!")
            
            # Command to remove the cube - safer approach
            command = {
                "type": "execute_code",
                "params": {
                    "code": """
import bpy

print("🔍 Checking scene objects...")

# Get list of all objects before deletion
all_objects = list(bpy.data.objects)
print(f"Objects in scene: {[obj.name for obj in all_objects]}")

# Remove objects by name
objects_to_remove = ["Cube", "Light", "Camera"]

for obj_name in objects_to_remove:
    obj = bpy.data.objects.get(obj_name)
    if obj:
        print(f"🗑️ Removing {obj_name}...")
        bpy.data.objects.remove(obj, do_unlink=True)
        print(f"✅ Removed {obj_name}")
    else:
        print(f"ℹ️ {obj_name} not found")

# Show what objects remain
remaining_objects = [obj.name for obj in bpy.data.objects]
print(f"📋 Remaining objects: {remaining_objects}")

# Update the scene
bpy.context.view_layer.update()
print("🔄 Scene updated")
"""
                }
            }
            
            print(f"🗑️ Removing default objects...")
            
            # Send the command
            message = json.dumps(command) + '\n'
            s.sendall(message.encode('utf-8'))
            print(f"📤 Sent: remove_objects command")
            
            # Get response
            response = s.recv(4096).decode('utf-8')
            print(f"📥 Received: {len(response)} bytes")
            
            try:
                result = json.loads(response)
                print(f"✅ Response: {result}")
                
                if result.get("status") == "success":
                    print("🎉 SUCCESS! Default objects removed!")
                    print("🔴 Your scene should now be clean with just the red sphere!")
                else:
                    print(f"❌ Command failed: {result.get('message', 'Unknown error')}")
                    
            except json.JSONDecodeError:
                print(f"Raw response: {response}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🗑️ Removing Default Objects from Blender Scene - V2")
    print("=" * 55)
    remove_cube_from_blender_v2()
