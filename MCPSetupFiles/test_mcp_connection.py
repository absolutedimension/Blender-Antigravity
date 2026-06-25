"""
Test script to verify Blender MCP connection
Run this in Blender's scripting console to test basic functionality
"""

import bpy

def test_basic_operations():
    """Test basic Blender operations that MCP would use"""
    
    print("=" * 50)
    print("Testing Blender MCP Functionality")
    print("=" * 50)
    
    # Clear existing mesh objects
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False, confirm=False)
    
    # Test 1: Create a cube
    print("\n✓ Test 1: Creating a cube...")
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
    cube = bpy.context.active_object
    cube.name = "MCP_Test_Cube"
    print(f"  Created: {cube.name}")
    
    # Test 2: Create a sphere
    print("\n✓ Test 2: Creating a sphere...")
    bpy.ops.mesh.primitive_uv_sphere_add(location=(3, 0, 0), radius=1)
    sphere = bpy.context.active_object
    sphere.name = "MCP_Test_Sphere"
    print(f"  Created: {sphere.name}")
    
    # Test 3: Create a material
    print("\n✓ Test 3: Creating and applying material...")
    mat = bpy.data.materials.new(name="MCP_Red_Material")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs['Base Color'].default_value = (1, 0, 0, 1)  # Red
    
    # Apply material to cube
    if cube.data.materials:
        cube.data.materials[0] = mat
    else:
        cube.data.materials.append(mat)
    print(f"  Applied red material to {cube.name}")
    
    # Test 4: Add lighting
    print("\n✓ Test 4: Adding light...")
    bpy.ops.object.light_add(type='SUN', location=(5, 5, 5))
    light = bpy.context.active_object
    light.name = "MCP_Test_Light"
    print(f"  Created: {light.name}")
    
    # Test 5: Add camera
    print("\n✓ Test 5: Adding camera...")
    bpy.ops.object.camera_add(location=(7, -7, 5))
    camera = bpy.context.active_object
    camera.name = "MCP_Test_Camera"
    camera.rotation_euler = (1.1, 0, 0.785)
    bpy.context.scene.camera = camera
    print(f"  Created: {camera.name}")
    
    # Test 6: Query scene info
    print("\n✓ Test 6: Querying scene information...")
    print(f"  Total objects in scene: {len(bpy.data.objects)}")
    print(f"  Mesh objects: {len([o for o in bpy.data.objects if o.type == 'MESH'])}")
    print(f"  Lights: {len([o for o in bpy.data.objects if o.type == 'LIGHT'])}")
    print(f"  Cameras: {len([o for o in bpy.data.objects if o.type == 'CAMERA'])}")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed successfully!")
    print("MCP connection should work if these operations ran smoothly.")
    print("=" * 50)

# Run the tests
if __name__ == "__main__":
    test_basic_operations()

