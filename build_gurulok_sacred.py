#!/usr/bin/env python3
"""
Gurulok Sacred Spaces - Blender Scene Builder via MCP
- luxury_room temple interior
- Multiple small glow_orbs as floating meditation lights
- rainbow_cloud mystical atmosphere
- teaching_avatar meditating figure
- Golden skybox
"""

import socket
import json
import time
import sys

HOST = 'localhost'
PORT = 9876
TIMEOUT = 60

def send_command(code, description=""):
    if description:
        print(f"\n{'='*60}")
        print(f"  {description}")
        print(f"{'='*60}")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT)
            s.connect((HOST, PORT))
            command = {"type": "execute_code", "params": {"code": code}}
            s.sendall((json.dumps(command) + "\n").encode('utf-8'))
            s.shutdown(socket.SHUT_WR)
            response = ""
            while True:
                try:
                    chunk = s.recv(8192).decode('utf-8')
                    if not chunk: break
                    response += chunk
                except: break
            print(f"  Response: {response[:400]}")
            return response
    except Exception as e:
        print(f"  ERROR: {e}")
        return None


# ============================================================
# STEP 1: Clear scene + Golden Skybox + Render Settings
# ============================================================
step1_code = r"""
import bpy
import math

# Clear everything
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in bpy.data.meshes:
    if block.users == 0: bpy.data.meshes.remove(block)
for block in bpy.data.materials:
    if block.users == 0: bpy.data.materials.remove(block)
for block in bpy.data.lights:
    if block.users == 0: bpy.data.lights.remove(block)
for block in bpy.data.cameras:
    if block.users == 0: bpy.data.cameras.remove(block)

# Render settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 240  # 10 seconds at 24fps
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 0, 0) else 'BLENDER_EEVEE'

# Enable bloom
if hasattr(scene.eevee, 'use_bloom'):
    scene.eevee.use_bloom = True
    scene.eevee.bloom_threshold = 0.2
    scene.eevee.bloom_intensity = 1.0
    scene.eevee.bloom_radius = 7.0

# --- GOLDEN SKYBOX ---
world = bpy.data.worlds.get('World')
if not world:
    world = bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
nodes = world.node_tree.nodes
links = world.node_tree.links
nodes.clear()

# Background
bg = nodes.new('ShaderNodeBackground')
bg.location = (200, 0)

output = nodes.new('ShaderNodeOutputWorld')
output.location = (500, 0)

# Texture coordinate
tex_coord = nodes.new('ShaderNodeTexCoord')
tex_coord.location = (-800, 0)

# Gradient - vertical golden fade
mapping = nodes.new('ShaderNodeMapping')
mapping.location = (-600, 0)
mapping.inputs['Rotation'].default_value = (math.radians(90), 0, 0)

gradient = nodes.new('ShaderNodeTexGradient')
gradient.gradient_type = 'LINEAR'
gradient.location = (-400, 0)

# Golden color ramp
ramp = nodes.new('ShaderNodeValToRGB')
ramp.location = (-200, 0)
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color = (0.15, 0.08, 0.02, 1.0)  # Deep warm brown
ramp.color_ramp.elements[1].position = 0.4
ramp.color_ramp.elements[1].color = (0.6, 0.35, 0.08, 1.0)   # Rich gold
e2 = ramp.color_ramp.elements.new(0.7)
e2.color = (0.9, 0.65, 0.15, 1.0)  # Bright gold
e3 = ramp.color_ramp.elements.new(1.0)
e3.color = (1.0, 0.85, 0.4, 1.0)   # Light golden glow

# Noise for subtle variation
noise = nodes.new('ShaderNodeTexNoise')
noise.location = (-400, -200)
noise.inputs['Scale'].default_value = 3.0
noise.inputs['Detail'].default_value = 6.0

mix_color = nodes.new('ShaderNodeMixRGB')
mix_color.location = (0, 0)
mix_color.blend_type = 'OVERLAY'
mix_color.inputs['Fac'].default_value = 0.15

# Volume scatter for hazy sacred atmosphere
vol = nodes.new('ShaderNodeVolumeScatter')
vol.location = (200, -200)
vol.inputs['Color'].default_value = (1.0, 0.85, 0.5, 1.0)
vol.inputs['Density'].default_value = 0.015

links.new(tex_coord.outputs['Generated'], mapping.inputs['Vector'])
links.new(mapping.outputs['Vector'], gradient.inputs['Vector'])
links.new(gradient.outputs['Color'], ramp.inputs['Fac'])
links.new(tex_coord.outputs['Generated'], noise.inputs['Vector'])
links.new(ramp.outputs['Color'], mix_color.inputs['Color1'])
links.new(noise.outputs['Color'], mix_color.inputs['Color2'])
links.new(mix_color.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 0.8
links.new(bg.outputs['Background'], output.inputs['Surface'])
links.new(vol.outputs['Volume'], output.inputs['Volume'])

print("Step 1 DONE: Golden skybox + render setup")
"""

# ============================================================
# STEP 2: Luxury Room - Temple Interior
# ============================================================
step2_code = r"""
import bpy
import math

# --- FLOOR: Ornate marble floor ---
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = "luxury_room_floor"

# Marble material
mat_floor = bpy.data.materials.new(name="MarbleFloor")
mat_floor.use_nodes = True
fn = mat_floor.node_tree.nodes
fl = mat_floor.node_tree.links
fn.clear()

output = fn.new('ShaderNodeOutputMaterial')
output.location = (600, 0)
princ = fn.new('ShaderNodeBsdfPrincipled')
princ.location = (300, 0)
princ.inputs['Base Color'].default_value = (0.85, 0.78, 0.65, 1.0)  # Warm cream marble
princ.inputs['Metallic'].default_value = 0.0
princ.inputs['Roughness'].default_value = 0.15
princ.inputs['Specular IOR Level'].default_value = 0.5 if 'Specular IOR Level' in princ.inputs else 0

# Marble veins via wave texture
wave = fn.new('ShaderNodeTexWave')
wave.location = (-200, 0)
wave.wave_type = 'BANDS'
wave.inputs['Scale'].default_value = 4.0
wave.inputs['Distortion'].default_value = 8.0
wave.inputs['Detail'].default_value = 4.0

noise = fn.new('ShaderNodeTexNoise')
noise.location = (-200, -200)
noise.inputs['Scale'].default_value = 12.0

mix_marble = fn.new('ShaderNodeMixRGB')
mix_marble.location = (100, 0)
mix_marble.inputs['Fac'].default_value = 0.3
mix_marble.inputs['Color1'].default_value = (0.85, 0.78, 0.65, 1.0)
mix_marble.inputs['Color2'].default_value = (0.65, 0.55, 0.4, 1.0)

fl.new(wave.outputs['Color'], mix_marble.inputs['Fac'])
fl.new(mix_marble.outputs['Color'], princ.inputs['Base Color'])
fl.new(princ.outputs['BSDF'], output.inputs['Surface'])
floor.data.materials.append(mat_floor)

# --- PILLARS: 8 ornate golden pillars in octagonal layout ---
pillar_mat = bpy.data.materials.new(name="GoldenPillar")
pillar_mat.use_nodes = True
pn = pillar_mat.node_tree.nodes
pl = pillar_mat.node_tree.links
pn.clear()
p_out = pn.new('ShaderNodeOutputMaterial')
p_out.location = (400, 0)
p_princ = pn.new('ShaderNodeBsdfPrincipled')
p_princ.location = (0, 0)
p_princ.inputs['Base Color'].default_value = (0.85, 0.65, 0.15, 1.0)  # Gold
p_princ.inputs['Metallic'].default_value = 0.95
p_princ.inputs['Roughness'].default_value = 0.25
pl.new(p_princ.outputs['BSDF'], p_out.inputs['Surface'])

radius = 7.0
for i in range(8):
    angle = i * (2 * math.pi / 8)
    x = radius * math.cos(angle)
    y = radius * math.sin(angle)

    # Main pillar shaft
    bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=8, location=(x, y, 4))
    pillar = bpy.context.active_object
    pillar.name = f"pillar_{i+1}"
    bpy.ops.object.shade_smooth()
    pillar.data.materials.append(pillar_mat)

    # Pillar base (wider)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=0.6, location=(x, y, 0.3))
    base = bpy.context.active_object
    base.name = f"pillar_base_{i+1}"
    bpy.ops.object.shade_smooth()
    base.data.materials.append(pillar_mat)

    # Pillar capital (top ornament)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.55, depth=0.5, location=(x, y, 7.75))
    cap = bpy.context.active_object
    cap.name = f"pillar_cap_{i+1}"
    bpy.ops.object.shade_smooth()
    cap.data.materials.append(pillar_mat)

# --- DOME / CEILING ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=10, segments=64, ring_count=32, location=(0, 0, 8))
dome = bpy.context.active_object
dome.name = "temple_dome"
bpy.ops.object.shade_smooth()

# Only keep upper half
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')

# Dome material - dark gold interior with subtle pattern
mat_dome = bpy.data.materials.new(name="DomeMaterial")
mat_dome.use_nodes = True
dn = mat_dome.node_tree.nodes
dl = mat_dome.node_tree.links
dn.clear()
d_out = dn.new('ShaderNodeOutputMaterial')
d_out.location = (400, 0)
d_princ = dn.new('ShaderNodeBsdfPrincipled')
d_princ.location = (0, 0)
d_princ.inputs['Base Color'].default_value = (0.4, 0.28, 0.08, 1.0)  # Dark gold
d_princ.inputs['Metallic'].default_value = 0.8
d_princ.inputs['Roughness'].default_value = 0.4
dl.new(d_princ.outputs['BSDF'], d_out.inputs['Surface'])
dome.data.materials.append(mat_dome)

# Scale dome to be flatter (dome shape)
dome.scale = (1, 1, 0.5)

# --- CENTRAL PLATFORM / ALTAR ---
bpy.ops.mesh.primitive_cylinder_add(radius=2.0, depth=0.4, location=(0, 0, 0.2))
altar = bpy.context.active_object
altar.name = "meditation_altar"
bpy.ops.object.shade_smooth()

mat_altar = bpy.data.materials.new(name="AltarMarble")
mat_altar.use_nodes = True
an = mat_altar.node_tree.nodes
al = mat_altar.node_tree.links
an.clear()
a_out = an.new('ShaderNodeOutputMaterial')
a_out.location = (400, 0)
a_princ = an.new('ShaderNodeBsdfPrincipled')
a_princ.location = (0, 0)
a_princ.inputs['Base Color'].default_value = (0.95, 0.9, 0.8, 1.0)  # White marble
a_princ.inputs['Metallic'].default_value = 0.0
a_princ.inputs['Roughness'].default_value = 0.1
al.new(a_princ.outputs['BSDF'], a_out.inputs['Surface'])
altar.data.materials.append(mat_altar)

# Step on the altar
bpy.ops.mesh.primitive_cylinder_add(radius=2.5, depth=0.15, location=(0, 0, 0.075))
step1 = bpy.context.active_object
step1.name = "altar_step_1"
bpy.ops.object.shade_smooth()
step1.data.materials.append(mat_altar)

bpy.ops.mesh.primitive_cylinder_add(radius=3.0, depth=0.15, location=(0, 0, 0))
step2_obj = bpy.context.active_object
step2_obj.name = "altar_step_2"
bpy.ops.object.shade_smooth()
step2_obj.data.materials.append(mat_altar)

print("Step 2 DONE: Temple interior with pillars, dome, altar")
"""

# ============================================================
# STEP 3: Multiple Glow Orbs - Floating Meditation Lights
# ============================================================
step3_code = r"""
import bpy
import math
import random

random.seed(42)  # Reproducible placement

# Glow orb emission material
def create_orb_material(name, color, strength):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (400, 0)

    mix = nodes.new('ShaderNodeMixShader')
    mix.location = (200, 0)

    emission = nodes.new('ShaderNodeEmission')
    emission.location = (0, 100)
    emission.inputs['Color'].default_value = color
    emission.inputs['Strength'].default_value = strength

    transparent = nodes.new('ShaderNodeBsdfTransparent')
    transparent.location = (0, -100)
    transparent.inputs['Color'].default_value = color

    fresnel = nodes.new('ShaderNodeFresnel')
    fresnel.location = (-200, 50)
    fresnel.inputs['IOR'].default_value = 1.1

    links.new(fresnel.outputs['Fac'], mix.inputs['Fac'])
    links.new(emission.outputs['Emission'], mix.inputs[1])
    links.new(transparent.outputs['BSDF'], mix.inputs[2])
    links.new(mix.outputs['Shader'], output.inputs['Surface'])

    return mat

# Create warm golden orb material
mat_warm = create_orb_material("WarmOrb", (1.0, 0.8, 0.3, 1.0), 12.0)
# Amber orb
mat_amber = create_orb_material("AmberOrb", (1.0, 0.6, 0.15, 1.0), 10.0)
# Soft white
mat_white = create_orb_material("SoftWhiteOrb", (1.0, 0.95, 0.85, 1.0), 8.0)

orb_materials = [mat_warm, mat_amber, mat_white]

# Create 16 floating orbs at various heights and positions
orb_positions = [
    # Inner ring (close to altar) - 6 orbs
    (1.5, 0, 2.5), (-1.5, 0, 3.0), (0, 1.5, 2.8),
    (0, -1.5, 2.3), (1.0, 1.0, 3.2), (-1.0, -1.0, 2.6),
    # Mid ring - 6 orbs
    (3.5, 2.0, 4.0), (-3.0, 3.0, 3.5), (4.0, -1.5, 4.5),
    (-2.5, -3.5, 3.8), (0, 4.0, 5.0), (0, -4.0, 4.2),
    # Outer high ring - 4 orbs near pillars
    (5.0, 0, 5.5), (-5.0, 0, 6.0), (0, 5.0, 5.8), (0, -5.0, 5.2),
]

scene = bpy.context.scene

for i, (x, y, z) in enumerate(orb_positions):
    size = random.uniform(0.08, 0.2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=size, segments=16, ring_count=8, location=(x, y, z))
    orb = bpy.context.active_object
    orb.name = f"glow_orb_{i+1:02d}"
    bpy.ops.object.shade_smooth()
    orb.data.materials.append(orb_materials[i % 3])

    # Also add a point light at each orb for actual illumination
    bpy.ops.object.light_add(type='POINT', location=(x, y, z))
    orb_light = bpy.context.active_object
    orb_light.name = f"orb_light_{i+1:02d}"
    orb_light.data.energy = random.uniform(20, 80)
    orb_light.data.color = orb_materials[i % 3].node_tree.nodes['Emission'].inputs['Color'].default_value[:3]
    orb_light.data.shadow_soft_size = 0.3

    # Animate: gentle floating bob + pulsing light
    freq = random.uniform(0.3, 0.8)  # Different speed per orb
    phase = random.uniform(0, 2 * math.pi)
    bob_height = random.uniform(0.1, 0.4)

    for frame in range(1, 241):
        t = (frame - 1) / 24.0
        offset_z = bob_height * math.sin(t * 2 * math.pi * freq + phase)
        orb.location = (x, y, z + offset_z)
        orb.keyframe_insert(data_path="location", frame=frame)
        orb_light.location = (x, y, z + offset_z)
        orb_light.keyframe_insert(data_path="location", frame=frame)

        # Pulse light energy
        energy_base = orb_light.data.energy
        pulse = energy_base * (0.7 + 0.3 * math.sin(t * 2 * math.pi * freq * 2 + phase))
        orb_light.data.energy = pulse
        orb_light.data.keyframe_insert(data_path="energy", frame=frame)
        orb_light.data.energy = energy_base  # Reset for next orb

print("Step 3 DONE: 16 floating glow orbs with bobbing + pulsing animation")
"""

# ============================================================
# STEP 4: Rainbow Cloud - Mystical Atmosphere
# ============================================================
step4_code = r"""
import bpy
import math

# Create cloud-like volumes using multiple overlapping spheres with volumetric material

# Rainbow cloud material
mat_cloud = bpy.data.materials.new(name="RainbowCloud")
mat_cloud.use_nodes = True
cn = mat_cloud.node_tree.nodes
cl = mat_cloud.node_tree.links
cn.clear()

output = cn.new('ShaderNodeOutputMaterial')
output.location = (800, 0)

# Volume principled for cloud look
vol_princ = cn.new('ShaderNodeVolumePrincipled')
vol_princ.location = (400, 0)
vol_princ.inputs['Color'].default_value = (1.0, 0.95, 0.85, 1.0)
vol_princ.inputs['Density'].default_value = 0.8
vol_princ.inputs['Anisotropy'].default_value = 0.3
if 'Emission Strength' in vol_princ.inputs:
    vol_princ.inputs['Emission Strength'].default_value = 0.5
    vol_princ.inputs['Emission Color'].default_value = (1.0, 0.8, 0.5, 1.0)

# Rainbow color via object coordinates
tex_coord = cn.new('ShaderNodeTexCoord')
tex_coord.location = (-400, 0)

separate = cn.new('ShaderNodeSeparateXYZ')
separate.location = (-200, 0)

# Color ramp for rainbow gradient
rainbow_ramp = cn.new('ShaderNodeValToRGB')
rainbow_ramp.location = (0, 0)
elems = rainbow_ramp.color_ramp.elements
elems[0].position = 0.0
elems[0].color = (0.8, 0.2, 0.3, 1.0)    # Red/pink
elems[1].position = 0.25
elems[1].color = (1.0, 0.7, 0.1, 1.0)    # Orange/gold
e2 = elems.new(0.5)
e2.color = (0.3, 0.8, 0.4, 1.0)          # Green
e3 = elems.new(0.75)
e3.color = (0.2, 0.5, 0.9, 1.0)          # Blue
e4 = elems.new(1.0)
e4.color = (0.6, 0.3, 0.8, 1.0)          # Purple

# Noise to break up uniform color
noise = cn.new('ShaderNodeTexNoise')
noise.location = (-200, -200)
noise.inputs['Scale'].default_value = 2.0
noise.inputs['Detail'].default_value = 8.0

# Mix rainbow with noise for density variation
mix_density = cn.new('ShaderNodeMath')
mix_density.location = (200, -200)
mix_density.operation = 'MULTIPLY'

cl.new(tex_coord.outputs['Object'], separate.inputs['Vector'])
cl.new(separate.outputs['X'], rainbow_ramp.inputs['Fac'])
cl.new(rainbow_ramp.outputs['Color'], vol_princ.inputs['Color'])
cl.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
cl.new(noise.outputs['Fac'], mix_density.inputs[0])
mix_density.inputs[1].default_value = 1.5
cl.new(mix_density.outputs['Value'], vol_princ.inputs['Density'])
cl.new(vol_princ.outputs['Volume'], output.inputs['Volume'])

# Create cloud clusters at dome level
cloud_positions = [
    (3, 2, 6.5, 2.5, 1.5),   # x, y, z, scale_x, scale_z
    (-3, -2, 7.0, 3.0, 1.0),
    (0, 4, 6.0, 2.0, 1.2),
    (-4, 1, 6.8, 2.8, 0.8),
    (2, -3, 7.2, 2.2, 1.0),
    (0, 0, 7.5, 4.0, 1.5),   # Central large cloud
]

for i, (x, y, z, sx, sz) in enumerate(cloud_positions):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=16, ring_count=8, location=(x, y, z))
    cloud = bpy.context.active_object
    cloud.name = f"rainbow_cloud_{i+1}"
    cloud.scale = (sx, sx * 0.8, sz)
    bpy.ops.object.shade_smooth()
    cloud.data.materials.append(mat_cloud)

    # Gentle drift animation
    drift_speed = 0.15 + i * 0.03
    for frame in range(1, 241):
        t = (frame - 1) / 24.0
        cloud.location.x = x + 0.5 * math.sin(t * drift_speed * 2 * math.pi)
        cloud.location.y = y + 0.3 * math.cos(t * drift_speed * 2 * math.pi + i)
        cloud.keyframe_insert(data_path="location", frame=frame)

print("Step 4 DONE: Rainbow cloud mystical atmosphere at dome level")
"""

# ============================================================
# STEP 5: Teaching Avatar - Meditating Figure
# ============================================================
step5_code = r"""
import bpy
import math

# Build a stylized meditating figure from primitives
# Seated cross-legged silhouette on the altar

avatar_mat = bpy.data.materials.new(name="AvatarMaterial")
avatar_mat.use_nodes = True
an = avatar_mat.node_tree.nodes
al = avatar_mat.node_tree.links
an.clear()
a_out = an.new('ShaderNodeOutputMaterial')
a_out.location = (600, 0)
a_princ = an.new('ShaderNodeBsdfPrincipled')
a_princ.location = (0, 0)
a_princ.inputs['Base Color'].default_value = (0.15, 0.08, 0.03, 1.0)  # Dark bronze
a_princ.inputs['Metallic'].default_value = 0.85
a_princ.inputs['Roughness'].default_value = 0.3
if 'Emission Color' in a_princ.inputs:
    a_princ.inputs['Emission Color'].default_value = (0.8, 0.5, 0.1, 1.0)
    a_princ.inputs['Emission Strength'].default_value = 0.3
al.new(a_princ.outputs['BSDF'], a_out.inputs['Surface'])

# Aura/halo material
aura_mat = bpy.data.materials.new(name="AuraMaterial")
aura_mat.use_nodes = True
hn = aura_mat.node_tree.nodes
hl = aura_mat.node_tree.links
hn.clear()
h_out = hn.new('ShaderNodeOutputMaterial')
h_out.location = (400, 0)
h_emit = hn.new('ShaderNodeEmission')
h_emit.location = (0, 0)
h_emit.inputs['Color'].default_value = (1.0, 0.85, 0.3, 1.0)  # Golden glow
h_emit.inputs['Strength'].default_value = 5.0
h_trans = hn.new('ShaderNodeBsdfTransparent')
h_trans.location = (0, -150)
h_mix = hn.new('ShaderNodeMixShader')
h_mix.location = (200, 0)
h_mix.inputs['Fac'].default_value = 0.6
h_fres = hn.new('ShaderNodeFresnel')
h_fres.location = (-200, 50)
h_fres.inputs['IOR'].default_value = 1.05
hl.new(h_fres.outputs['Fac'], h_mix.inputs['Fac'])
hl.new(h_emit.outputs['Emission'], h_mix.inputs[1])
hl.new(h_trans.outputs['BSDF'], h_mix.inputs[2])
hl.new(h_mix.outputs['Shader'], h_out.inputs['Surface'])

avatar_z = 0.4  # On top of altar

# --- TORSO ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, avatar_z + 1.2))
torso = bpy.context.active_object
torso.name = "avatar_torso"
torso.scale = (0.7, 0.5, 1.0)
bpy.ops.object.shade_smooth()
torso.data.materials.append(avatar_mat)

# --- HEAD ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, segments=32, ring_count=16, location=(0, 0, avatar_z + 2.0))
head = bpy.context.active_object
head.name = "avatar_head"
bpy.ops.object.shade_smooth()
head.data.materials.append(avatar_mat)

# --- LEGS (crossed) ---
# Left thigh
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.8, location=(-0.25, 0, avatar_z + 0.35))
l_thigh = bpy.context.active_object
l_thigh.name = "avatar_left_thigh"
l_thigh.rotation_euler = (0, math.radians(80), math.radians(20))
bpy.ops.object.shade_smooth()
l_thigh.data.materials.append(avatar_mat)

# Right thigh
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.8, location=(0.25, 0, avatar_z + 0.35))
r_thigh = bpy.context.active_object
r_thigh.name = "avatar_right_thigh"
r_thigh.rotation_euler = (0, math.radians(-80), math.radians(-20))
bpy.ops.object.shade_smooth()
r_thigh.data.materials.append(avatar_mat)

# --- ARMS (meditation mudra pose) ---
# Left arm
bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.7, location=(-0.55, 0, avatar_z + 0.9))
l_arm = bpy.context.active_object
l_arm.name = "avatar_left_arm"
l_arm.rotation_euler = (0, math.radians(60), math.radians(-30))
bpy.ops.object.shade_smooth()
l_arm.data.materials.append(avatar_mat)

# Left forearm
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.5, location=(-0.3, 0.1, avatar_z + 0.55))
l_forearm = bpy.context.active_object
l_forearm.name = "avatar_left_forearm"
l_forearm.rotation_euler = (math.radians(-20), math.radians(-30), 0)
bpy.ops.object.shade_smooth()
l_forearm.data.materials.append(avatar_mat)

# Right arm
bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.7, location=(0.55, 0, avatar_z + 0.9))
r_arm = bpy.context.active_object
r_arm.name = "avatar_right_arm"
r_arm.rotation_euler = (0, math.radians(-60), math.radians(30))
bpy.ops.object.shade_smooth()
r_arm.data.materials.append(avatar_mat)

# Right forearm
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.5, location=(0.3, 0.1, avatar_z + 0.55))
r_forearm = bpy.context.active_object
r_forearm.name = "avatar_right_forearm"
r_forearm.rotation_euler = (math.radians(-20), math.radians(30), 0)
bpy.ops.object.shade_smooth()
r_forearm.data.materials.append(avatar_mat)

# --- HANDS resting on knees (small spheres) ---
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(-0.35, 0.15, avatar_z + 0.35))
l_hand = bpy.context.active_object
l_hand.name = "avatar_left_hand"
bpy.ops.object.shade_smooth()
l_hand.data.materials.append(avatar_mat)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0.35, 0.15, avatar_z + 0.35))
r_hand = bpy.context.active_object
r_hand.name = "avatar_right_hand"
bpy.ops.object.shade_smooth()
r_hand.data.materials.append(avatar_mat)

# --- GOLDEN AURA / HALO behind head ---
bpy.ops.mesh.primitive_torus_add(
    major_radius=0.55, minor_radius=0.04,
    location=(0, -0.05, avatar_z + 2.0)
)
halo = bpy.context.active_object
halo.name = "avatar_halo"
halo.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.shade_smooth()
halo.data.materials.append(aura_mat)

# Large aura sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(0, 0, avatar_z + 1.3))
aura = bpy.context.active_object
aura.name = "avatar_aura"
bpy.ops.object.shade_smooth()
aura.data.materials.append(aura_mat)

# Subtle breathing animation on torso
scene = bpy.context.scene
for frame in range(1, 241):
    t = (frame - 1) / 24.0
    breath = 1.0 + 0.03 * math.sin(t * 2 * math.pi * 0.25)  # Slow breath
    torso.scale = (0.7 * breath, 0.5 * breath, 1.0)
    torso.keyframe_insert(data_path="scale", frame=frame)

# Aura pulsing
aura_emit = aura_mat.node_tree.nodes['Emission']
for frame in range(1, 241):
    t = (frame - 1) / 24.0
    strength = 3.0 + 2.0 * math.sin(t * 2 * math.pi * 0.4)
    aura_emit.inputs['Strength'].default_value = strength
    aura_emit.inputs['Strength'].keyframe_insert(data_path="default_value", frame=frame)

# Halo slow rotation
for frame in range(1, 241):
    t = (frame - 1) / 24.0
    halo.rotation_euler = (math.radians(90), 0, t * 0.3)
    halo.keyframe_insert(data_path="rotation_euler", frame=frame)

print("Step 5 DONE: Teaching avatar meditating figure with aura and breathing")
"""

# ============================================================
# STEP 6: Camera + Main Lighting
# ============================================================
step6_code = r"""
import bpy
import math

# --- CAMERA ---
bpy.ops.object.camera_add(location=(0, -10, 4))
camera = bpy.context.active_object
camera.name = "SacredCamera"
camera.rotation_euler = (math.radians(75), 0, 0)
camera.data.lens = 35
camera.data.dof.use_dof = True
camera.data.dof.aperture_fstop = 4.0
camera.data.dof.focus_distance = 10.0
bpy.context.scene.camera = camera

# Slow orbit around the avatar
for frame in range(1, 241):
    t = (frame - 1) / 24.0
    angle = t * 0.15  # Very slow orbit
    cam_x = 10 * math.sin(angle)
    cam_y = -10 * math.cos(angle)
    cam_z = 3.5 + 0.5 * math.sin(t * 0.3)
    camera.location = (cam_x, cam_y, cam_z)
    camera.keyframe_insert(data_path="location", frame=frame)

    # Always look at center/avatar
    direction = mathutils_look_at = None
    # Use track constraint instead
    pass

# Track to constraint for camera to always look at avatar
track = camera.constraints.new('TRACK_TO')
track.target = bpy.data.objects.get("avatar_head")
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'

# --- KEY LIGHT: Warm top light (divine light from dome) ---
bpy.ops.object.light_add(type='AREA', location=(0, 0, 7.5))
key_light = bpy.context.active_object
key_light.name = "divine_light"
key_light.data.energy = 500
key_light.data.color = (1.0, 0.9, 0.7)
key_light.data.size = 4
key_light.rotation_euler = (0, 0, 0)  # Pointing straight down

# --- FILL LIGHTS: Warm tones from sides ---
bpy.ops.object.light_add(type='AREA', location=(5, -3, 3))
fill1 = bpy.context.active_object
fill1.name = "fill_warm_1"
fill1.data.energy = 150
fill1.data.color = (1.0, 0.75, 0.4)
fill1.data.size = 3

bpy.ops.object.light_add(type='AREA', location=(-5, -3, 3))
fill2 = bpy.context.active_object
fill2.name = "fill_warm_2"
fill2.data.energy = 150
fill2.data.color = (1.0, 0.8, 0.5)
fill2.data.size = 3

# --- RIM LIGHT: Behind avatar for sacred backlight ---
bpy.ops.object.light_add(type='SPOT', location=(0, 3, 5))
rim = bpy.context.active_object
rim.name = "sacred_rim_light"
rim.data.energy = 800
rim.data.color = (1.0, 0.85, 0.4)
rim.data.spot_size = math.radians(60)
rim.data.spot_blend = 0.5
rim_track = rim.constraints.new('TRACK_TO')
rim_track.target = bpy.data.objects.get("avatar_torso")
rim_track.track_axis = 'TRACK_NEGATIVE_Z'
rim_track.up_axis = 'UP_Y'

# Set frame to 1
bpy.context.scene.frame_set(1)

# Print scene summary
objects = [o.name for o in bpy.data.objects]
print(f"Step 6 DONE: Camera + lighting. Total objects: {len(objects)}")
print("Gurulok Sacred Spaces scene COMPLETE!")
"""


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  GURULOK SACRED SPACES - Scene Builder")
    print("="*60)

    steps = [
        (step1_code, "Step 1: Golden skybox + render settings"),
        (step2_code, "Step 2: Luxury room temple interior"),
        (step3_code, "Step 3: Floating glow orbs (16 meditation lights)"),
        (step4_code, "Step 4: Rainbow cloud mystical atmosphere"),
        (step5_code, "Step 5: Teaching avatar (meditating figure)"),
        (step6_code, "Step 6: Camera orbit + sacred lighting"),
    ]

    for code, desc in steps:
        result = send_command(code, desc)
        if result is None:
            print(f"\nFAILED at: {desc}")
            print("Check Blender MCP on port 9876")
            sys.exit(1)
        time.sleep(0.5)

    print("\n" + "="*60)
    print("  GURULOK SACRED SPACES - BUILD COMPLETE!")
    print("  Press Numpad 0 for camera view")
    print("  Press Space to play animation")
    print("="*60)
