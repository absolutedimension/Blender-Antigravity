"""
Quick script to create a sphere in Blender
Run this in Blender's Scripting tab or via the Text Editor
"""

import bpy

# Clear selection
bpy.ops.object.select_all(action='DESELECT')

# Create a UV Sphere
bpy.ops.mesh.primitive_uv_sphere_add(
    radius=1,
    location=(0, 0, 0),
    segments=32,
    ring_count=16
)

# Get the created sphere
sphere = bpy.context.active_object
sphere.name = "My_Sphere"

# Add a material
mat = bpy.data.materials.new(name="Sphere_Material")
mat.use_nodes = True

# Get the Principled BSDF node
bsdf = mat.node_tree.nodes["Principled BSDF"]

# Set color to blue
bsdf.inputs['Base Color'].default_value = (0.2, 0.5, 1.0, 1.0)  # Blue color

# Assign material to sphere
if sphere.data.materials:
    sphere.data.materials[0] = mat
else:
    sphere.data.materials.append(mat)

print(f"✅ Created sphere '{sphere.name}' at location (0, 0, 0)")
print(f"✅ Applied blue material")

