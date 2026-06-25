import bpy
import math
import bmesh

# ─── Add bevel modifier to all blade objects ──────────────────────────────────
for obj in bpy.data.objects:
    if obj.name.startswith('Blade_'):
        mod = obj.modifiers.new('Bevel', 'BEVEL')
        mod.width = 0.04
        mod.segments = 4
        mod.profile = 0.7
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(50)

# ─── Add edge crease / circuit board dot geometry on blades ───────────────────
# Create circuit board dot (small cylinder) helper
def add_dot(location, radius=0.025, height=0.06, mat=None):
    bpy.ops.mesh.primitive_cylinder_add(
        radius=radius, depth=height,
        location=location
    )
    dot = bpy.context.active_object
    dot.name = 'CircuitDot'
    if mat:
        dot.data.materials.append(mat)
    return dot

# Add circuit line (thin box)
def add_line(start, end, width=0.012, height=0.05, mat=None):
    cx = (start[0] + end[0]) / 2
    cy = (start[1] + end[1]) / 2
    cz = (start[2] + end[2]) / 2
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    angle = math.atan2(dy, dx)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz))
    obj = bpy.context.active_object
    obj.scale = (length, width, height)
    obj.rotation_euler[2] = angle
    bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
    if mat:
        obj.data.materials.append(mat)
    return obj

# Circuit accent material (bright glow-ish dots)
def make_circuit_mat(name, r, g, b):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    em  = nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value   = (r, g, b, 1.0)
    em.inputs['Strength'].default_value = 1.8
    links.new(em.outputs['Emission'], out.inputs['Surface'])
    return mat

# Circuit dots for each blade (placed on top face, z ~= 0.38)
TOP_Z = 0.40

# Navy blade circuit dots (blue/cyan dots)
nav_circ_mat = make_circuit_mat('NavyCircuit', 0.3, 0.7, 1.0)
navy_dots = [
    (-0.55, 1.20, TOP_Z), (-0.75, 0.85, TOP_Z), (-0.30, 0.90, TOP_Z),
    (-0.60, 1.45, TOP_Z), (-0.90, 1.10, TOP_Z),
]
for pos in navy_dots:
    add_dot(pos, radius=0.028, height=0.05, mat=nav_circ_mat)

# Navy circuit lines
nav_lines = [
    ((-0.55,1.20,TOP_Z), (-0.75,0.85,TOP_Z)),
    ((-0.75,0.85,TOP_Z), (-0.30,0.90,TOP_Z)),
    ((-0.60,1.45,TOP_Z), (-0.55,1.20,TOP_Z)),
    ((-0.90,1.10,TOP_Z), (-0.75,0.85,TOP_Z)),
]
for s, e in nav_lines:
    add_line(s, e, mat=nav_circ_mat)

# Gold blade circuit dots (warm gold dots)
gold_circ_mat = make_circuit_mat('GoldCircuit', 1.0, 0.85, 0.2)
gold_dots = [
    (-0.20,-0.85, TOP_Z-0.03), ( 0.30,-1.00, TOP_Z-0.03),
    (-0.55,-0.70, TOP_Z-0.03), ( 0.05,-0.70, TOP_Z-0.03),
    (-0.70,-0.90, TOP_Z-0.03),
]
for pos in gold_dots:
    add_dot(pos, radius=0.028, height=0.05, mat=gold_circ_mat)

gold_lines = [
    ((-0.20,-0.85,TOP_Z-0.03), (0.30,-1.00,TOP_Z-0.03)),
    ((-0.55,-0.70,TOP_Z-0.03), (-0.20,-0.85,TOP_Z-0.03)),
    ((0.05,-0.70,TOP_Z-0.03),  (0.30,-1.00,TOP_Z-0.03)),
    ((-0.70,-0.90,TOP_Z-0.03), (-0.55,-0.70,TOP_Z-0.03)),
]
for s, e in gold_lines:
    add_line(s, e, mat=gold_circ_mat)

# Blue blade circuit dots (light blue dots)
blue_circ_mat = make_circuit_mat('BlueCircuit', 0.1, 0.6, 1.0)
blue_dots = [
    (0.75, 0.60, TOP_Z-0.06), (0.95, 0.30, TOP_Z-0.06),
    (0.55, 0.30, TOP_Z-0.06), (1.10, 0.55, TOP_Z-0.06),
    (0.80, 0.05, TOP_Z-0.06),
]
for pos in blue_dots:
    add_dot(pos, radius=0.028, height=0.05, mat=blue_circ_mat)

blue_lines = [
    ((0.75,0.60,TOP_Z-0.06), (0.95,0.30,TOP_Z-0.06)),
    ((0.75,0.60,TOP_Z-0.06), (0.55,0.30,TOP_Z-0.06)),
    ((1.10,0.55,TOP_Z-0.06), (0.95,0.30,TOP_Z-0.06)),
    ((0.95,0.30,TOP_Z-0.06), (0.80,0.05,TOP_Z-0.06)),
]
for s, e in blue_lines:
    add_line(s, e, mat=blue_circ_mat)

# ─── Join all circuit elements per blade (optional, keeps outliner clean) ─────
# Skip joining for simplicity

# ─── Add a subtle dark base platform ─────────────────────────────────────────
bpy.ops.mesh.primitive_cylinder_add(
    radius=2.3, depth=0.08, location=(0, 0, -0.06)
)
base = bpy.context.active_object
base.name = 'BasePlatform'
base_mat = bpy.data.materials.new('BasePlatform_mat')
base_mat.use_nodes = True
bsdf = base_mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.04, 0.05, 0.12, 1.0)
bsdf.inputs['Metallic'].default_value   = 0.9
bsdf.inputs['Roughness'].default_value  = 0.05
base.data.materials.append(base_mat)

print("Enhancements applied: bevels, circuit dots, base platform")
