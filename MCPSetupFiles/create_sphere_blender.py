# Create a sphere in Blender
import bpy

# Clear existing mesh objects (optional)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False, confirm=False)

# Create a sphere at position (2, 0, 0) with radius 1.0
bpy.ops.mesh.primitive_uv_sphere_add(
    location=(2, 0, 0),
    radius=1.0
)

# Get the created sphere
sphere = bpy.context.active_object
sphere.name = "MCP_Sphere"

# Create a red material for the sphere
mat = bpy.data.materials.new(name="Red_Material")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs['Base Color'].default_value = (1, 0, 0, 1)  # Red color

# Apply material to sphere
if sphere.data.materials:
    sphere.data.materials[0] = mat
else:
    sphere.data.materials.append(mat)

print(f"✅ Created sphere: {sphere.name}")
print(f"Location: {sphere.location}")
print(f"Material: {mat.name}")
print(f"Color: Red")

# Move the viewport to focus on the sphere
bpy.ops.view3d.view_selected()
