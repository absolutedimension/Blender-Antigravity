#!/usr/bin/env python3
"""
TrigunAI Logo Intro Builder - Sends scene setup commands to Blender via MCP
0-5s Logo Intro with:
- Golden glow_orb backdrop with pulsing animation
- particle_mote swarm sparkle effect
- god_ray_beam dramatic lighting
- Cosmic skybox
- TrigunAI + Meta Quest text
"""

import socket
import json
import time
import sys

HOST = 'localhost'
PORT = 9876
TIMEOUT = 30

def send_command(code, description=""):
    """Send a Python code command to Blender MCP server."""
    if description:
        print(f"\n{'='*60}")
        print(f"  {description}")
        print(f"{'='*60}")

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT)
            s.connect((HOST, PORT))

            command = {
                "type": "execute_code",
                "params": {
                    "code": code
                }
            }

            msg = json.dumps(command) + "\n"
            s.sendall(msg.encode('utf-8'))
            s.shutdown(socket.SHUT_WR)

            response = ""
            while True:
                try:
                    chunk = s.recv(8192).decode('utf-8')
                    if not chunk:
                        break
                    response += chunk
                except socket.timeout:
                    break

            print(f"  Response: {response[:500]}")
            return response

    except Exception as e:
        print(f"  ERROR: {e}")
        return None


# ============================================================
# STEP 1: Clear scene and configure render/world settings
# ============================================================
step1_code = r"""
import bpy
import math

# Clear existing objects
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Remove all orphan data
for block in bpy.data.meshes:
    if block.users == 0:
        bpy.data.meshes.remove(block)
for block in bpy.data.materials:
    if block.users == 0:
        bpy.data.materials.remove(block)
for block in bpy.data.lights:
    if block.users == 0:
        bpy.data.lights.remove(block)
for block in bpy.data.cameras:
    if block.users == 0:
        bpy.data.cameras.remove(block)

# Set render settings
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 120  # 5 seconds at 24fps
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 0, 0) else 'BLENDER_EEVEE'

# Enable bloom if EEVEE
if hasattr(scene.eevee, 'use_bloom'):
    scene.eevee.use_bloom = True
    scene.eevee.bloom_threshold = 0.3
    scene.eevee.bloom_intensity = 0.8
    scene.eevee.bloom_radius = 6.0

# Set up cosmic world/skybox
world = bpy.data.worlds.get('World')
if not world:
    world = bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True

nodes = world.node_tree.nodes
links = world.node_tree.links
nodes.clear()

# Background node
bg_node = nodes.new('ShaderNodeBackground')
bg_node.location = (0, 0)

# Output node
output_node = nodes.new('ShaderNodeOutputWorld')
output_node.location = (300, 0)

# Gradient for cosmic effect
tex_coord = nodes.new('ShaderNodeTexCoord')
tex_coord.location = (-800, 0)

mapping = nodes.new('ShaderNodeMapping')
mapping.location = (-600, 0)

gradient = nodes.new('ShaderNodeTexGradient')
gradient.gradient_type = 'SPHERICAL'
gradient.location = (-400, 0)

# Color ramp for cosmic colors (deep blue to black with subtle purple)
color_ramp = nodes.new('ShaderNodeValToRGB')
color_ramp.location = (-200, 0)
color_ramp.color_ramp.elements[0].position = 0.0
color_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.02, 1.0)  # Near black
color_ramp.color_ramp.elements[1].position = 0.7
color_ramp.color_ramp.elements[1].color = (0.01, 0.005, 0.04, 1.0)  # Deep dark blue-purple
elem = color_ramp.color_ramp.elements.new(1.0)
elem.color = (0.005, 0.002, 0.015, 1.0)  # Dark edges

# Noise for stars
noise = nodes.new('ShaderNodeTexNoise')
noise.location = (-400, -200)
noise.inputs['Scale'].default_value = 800.0
noise.inputs['Detail'].default_value = 16.0

star_ramp = nodes.new('ShaderNodeValToRGB')
star_ramp.location = (-200, -200)
star_ramp.color_ramp.elements[0].position = 0.62
star_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
star_ramp.color_ramp.elements[1].position = 0.64
star_ramp.color_ramp.elements[1].color = (1, 1, 1, 1)

# Mix stars with background
mix_node = nodes.new('ShaderNodeMixRGB')
mix_node.location = (0, -100)
mix_node.blend_type = 'ADD'
mix_node.inputs['Fac'].default_value = 0.4

# Connect nodes
links.new(tex_coord.outputs['Generated'], mapping.inputs['Vector'])
links.new(mapping.outputs['Vector'], gradient.inputs['Vector'])
links.new(gradient.outputs['Color'], color_ramp.inputs['Fac'])
links.new(tex_coord.outputs['Generated'], noise.inputs['Vector'])
links.new(noise.outputs['Fac'], star_ramp.inputs['Fac'])
links.new(color_ramp.outputs['Color'], mix_node.inputs['Color1'])
links.new(star_ramp.outputs['Color'], mix_node.inputs['Color2'])
links.new(mix_node.outputs['Color'], bg_node.inputs['Color'])
bg_node.inputs['Strength'].default_value = 1.0
links.new(bg_node.outputs['Background'], output_node.inputs['Surface'])

print("Step 1 DONE: Scene cleared, cosmic skybox created")
"""

# ============================================================
# STEP 2: Create golden glow_orb with pulsing animation
# ============================================================
step2_code = r"""
import bpy
import math

# Create the glow orb - a large sphere with golden emission
bpy.ops.mesh.primitive_uv_sphere_add(
    radius=2.5,
    segments=64,
    ring_count=32,
    location=(0, 0, 0.5)
)
glow_orb = bpy.context.active_object
glow_orb.name = "glow_orb"

# Smooth shading
bpy.ops.object.shade_smooth()

# Create golden emission material
mat = bpy.data.materials.new(name="GoldenGlow")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links
nodes.clear()

# Output
output = nodes.new('ShaderNodeOutputMaterial')
output.location = (600, 0)

# Mix Shader for glass + emission combo
mix = nodes.new('ShaderNodeMixShader')
mix.location = (400, 0)
mix.inputs['Fac'].default_value = 0.3

# Emission shader (golden)
emission = nodes.new('ShaderNodeEmission')
emission.location = (200, 100)
emission.inputs['Color'].default_value = (1.0, 0.75, 0.15, 1.0)  # Golden
emission.inputs['Strength'].default_value = 8.0

# Transparent shader for glow effect
transparent = nodes.new('ShaderNodeBsdfTransparent')
transparent.location = (200, -100)
transparent.inputs['Color'].default_value = (1.0, 0.85, 0.3, 1.0)

# Fresnel for edge glow
fresnel = nodes.new('ShaderNodeFresnel')
fresnel.location = (0, 50)
fresnel.inputs['IOR'].default_value = 1.2

# Layer Weight for more control
layer_weight = nodes.new('ShaderNodeLayerWeight')
layer_weight.location = (0, -50)
layer_weight.inputs['Blend'].default_value = 0.3

links.new(fresnel.outputs['Fac'], mix.inputs['Fac'])
links.new(emission.outputs['Emission'], mix.inputs[1])
links.new(transparent.outputs['BSDF'], mix.inputs[2])
links.new(mix.outputs['Shader'], output.inputs['Surface'])

# Enable transparency
mat.blend_method = 'BLEND' if hasattr(mat, 'blend_method') else None
mat.shadow_method = 'NONE' if hasattr(mat, 'shadow_method') else None

glow_orb.data.materials.append(mat)

# Animate pulsing (scale breathing)
scene = bpy.context.scene
for frame in range(1, 121):
    scene.frame_set(frame)
    t = (frame - 1) / 24.0  # time in seconds
    # Pulse: scale oscillates between 0.9 and 1.1
    pulse = 1.0 + 0.1 * math.sin(t * math.pi * 2 * 1.5)  # 1.5 Hz pulse
    glow_orb.scale = (pulse, pulse, pulse)
    glow_orb.keyframe_insert(data_path="scale", frame=frame)

# Animate emission strength pulsing
for frame in range(1, 121):
    t = (frame - 1) / 24.0
    strength = 6.0 + 4.0 * math.sin(t * math.pi * 2 * 1.5)
    emission.inputs['Strength'].default_value = strength
    emission.inputs['Strength'].keyframe_insert(data_path="default_value", frame=frame)

# Fade in: scale from 0 to full in first 0.5s (frames 1-12)
for frame in range(1, 13):
    scene.frame_set(frame)
    fade = frame / 12.0
    t = (frame - 1) / 24.0
    pulse = 1.0 + 0.1 * math.sin(t * math.pi * 2 * 1.5)
    glow_orb.scale = (pulse * fade, pulse * fade, pulse * fade)
    glow_orb.keyframe_insert(data_path="scale", frame=frame)

print("Step 2 DONE: Golden glow_orb created with pulsing animation")
"""

# ============================================================
# STEP 3: Add TrigunAI text and Meta Quest text
# ============================================================
step3_code = r"""
import bpy
import math

# --- TrigunAI INNOVATIONS text ---
# Main title: "TrigunAI"
bpy.ops.object.text_add(location=(0, 0, 0.5))
trigun_text = bpy.context.active_object
trigun_text.name = "TrigunAI_Text"
trigun_text.data.body = "TrigunAI"
trigun_text.data.align_x = 'CENTER'
trigun_text.data.align_y = 'CENTER'
trigun_text.data.size = 1.2
trigun_text.data.extrude = 0.08
trigun_text.data.bevel_depth = 0.02
trigun_text.data.bevel_resolution = 3

# Material for TrigunAI text - Blue/Teal gradient-like
mat_title = bpy.data.materials.new(name="TrigunAI_Material")
mat_title.use_nodes = True
tn = mat_title.node_tree.nodes
tl = mat_title.node_tree.links
tn.clear()

output = tn.new('ShaderNodeOutputMaterial')
output.location = (400, 0)

principled = tn.new('ShaderNodeBsdfPrincipled')
principled.location = (0, 0)
principled.inputs['Base Color'].default_value = (0.0, 0.45, 0.7, 1.0)  # Blue
principled.inputs['Metallic'].default_value = 0.9
principled.inputs['Roughness'].default_value = 0.15
if 'Emission Color' in principled.inputs:
    principled.inputs['Emission Color'].default_value = (0.0, 0.3, 0.6, 1.0)
    principled.inputs['Emission Strength'].default_value = 2.0
elif 'Emission' in principled.inputs:
    principled.inputs['Emission'].default_value = (0.0, 0.3, 0.6, 1.0)

tl.new(principled.outputs['BSDF'], output.inputs['Surface'])
trigun_text.data.materials.append(mat_title)

# Subtitle: "INNOVATIONS"
bpy.ops.object.text_add(location=(0, 0, -0.3))
innovations_text = bpy.context.active_object
innovations_text.name = "Innovations_Text"
innovations_text.data.body = "I N N O V A T I O N S"
innovations_text.data.align_x = 'CENTER'
innovations_text.data.align_y = 'CENTER'
innovations_text.data.size = 0.3
innovations_text.data.extrude = 0.03
innovations_text.data.bevel_depth = 0.005

# Material for INNOVATIONS - Gold
mat_innov = bpy.data.materials.new(name="Innovations_Material")
mat_innov.use_nodes = True
inn = mat_innov.node_tree.nodes
inl = mat_innov.node_tree.links
inn.clear()

output2 = inn.new('ShaderNodeOutputMaterial')
output2.location = (400, 0)
princ2 = inn.new('ShaderNodeBsdfPrincipled')
princ2.location = (0, 0)
princ2.inputs['Base Color'].default_value = (0.85, 0.65, 0.15, 1.0)  # Gold
princ2.inputs['Metallic'].default_value = 1.0
princ2.inputs['Roughness'].default_value = 0.2
inl.new(princ2.outputs['BSDF'], output2.inputs['Surface'])
innovations_text.data.materials.append(mat_innov)

# --- Meta Quest text ---
bpy.ops.object.text_add(location=(0, 0, -1.2))
meta_text = bpy.context.active_object
meta_text.name = "MetaQuest_Text"
meta_text.data.body = "Meta Quest"
meta_text.data.align_x = 'CENTER'
meta_text.data.align_y = 'CENTER'
meta_text.data.size = 0.5
meta_text.data.extrude = 0.04
meta_text.data.bevel_depth = 0.01

# Material for Meta Quest - White with subtle glow
mat_meta = bpy.data.materials.new(name="MetaQuest_Material")
mat_meta.use_nodes = True
mn = mat_meta.node_tree.nodes
ml = mat_meta.node_tree.links
mn.clear()

output3 = mn.new('ShaderNodeOutputMaterial')
output3.location = (400, 0)
princ3 = mn.new('ShaderNodeBsdfPrincipled')
princ3.location = (0, 0)
princ3.inputs['Base Color'].default_value = (0.95, 0.95, 1.0, 1.0)
princ3.inputs['Metallic'].default_value = 0.3
princ3.inputs['Roughness'].default_value = 0.3
if 'Emission Color' in princ3.inputs:
    princ3.inputs['Emission Color'].default_value = (0.8, 0.85, 1.0, 1.0)
    princ3.inputs['Emission Strength'].default_value = 1.5
elif 'Emission' in princ3.inputs:
    princ3.inputs['Emission'].default_value = (0.8, 0.85, 1.0, 1.0)
ml.new(princ3.outputs['BSDF'], output3.inputs['Surface'])
meta_text.data.materials.append(mat_meta)

# --- "Built in India" text ---
bpy.ops.object.text_add(location=(0, 0, -1.8))
india_text = bpy.context.active_object
india_text.name = "BuiltInIndia_Text"
india_text.data.body = "Built in India"
india_text.data.align_x = 'CENTER'
india_text.data.align_y = 'CENTER'
india_text.data.size = 0.35
india_text.data.extrude = 0.03

# Orange-white-green gradient material (Indian flag inspired)
mat_india = bpy.data.materials.new(name="India_Material")
mat_india.use_nodes = True
idn = mat_india.node_tree.nodes
idl = mat_india.node_tree.links
idn.clear()

output4 = idn.new('ShaderNodeOutputMaterial')
output4.location = (400, 0)
princ4 = idn.new('ShaderNodeBsdfPrincipled')
princ4.location = (0, 0)
princ4.inputs['Base Color'].default_value = (1.0, 0.6, 0.2, 1.0)  # Saffron-gold
princ4.inputs['Metallic'].default_value = 0.5
princ4.inputs['Roughness'].default_value = 0.3
if 'Emission Color' in princ4.inputs:
    princ4.inputs['Emission Color'].default_value = (1.0, 0.5, 0.1, 1.0)
    princ4.inputs['Emission Strength'].default_value = 1.0
elif 'Emission' in princ4.inputs:
    princ4.inputs['Emission'].default_value = (1.0, 0.5, 0.1, 1.0)
idl.new(princ4.outputs['BSDF'], output4.inputs['Surface'])
india_text.data.materials.append(mat_india)

# --- ANIMATE TEXT ---
scene = bpy.context.scene

# TrigunAI: fade in from top (frames 12-36, 0.5s-1.5s)
trigun_text.location = (0, 0, 3.0)
trigun_text.keyframe_insert(data_path="location", frame=12)
trigun_text.location = (0, 0, 0.5)
trigun_text.keyframe_insert(data_path="location", frame=36)

# INNOVATIONS: fade in slightly after (frames 24-42)
innovations_text.location = (0, 0, -3.0)
innovations_text.scale = (0.01, 0.01, 0.01)
innovations_text.keyframe_insert(data_path="location", frame=24)
innovations_text.keyframe_insert(data_path="scale", frame=24)
innovations_text.location = (0, 0, -0.3)
innovations_text.scale = (1, 1, 1)
innovations_text.keyframe_insert(data_path="location", frame=42)
innovations_text.keyframe_insert(data_path="scale", frame=42)

# Meta Quest: appear with god ray effect (frames 48-72, 2s-3s)
meta_text.scale = (0.01, 0.01, 0.01)
meta_text.keyframe_insert(data_path="scale", frame=48)
meta_text.scale = (1.1, 1.1, 1.1)
meta_text.keyframe_insert(data_path="scale", frame=66)
meta_text.scale = (1.0, 1.0, 1.0)
meta_text.keyframe_insert(data_path="scale", frame=72)

# Built in India: appear last (frames 72-96, 3s-4s)
india_text.scale = (0.01, 0.01, 0.01)
india_text.keyframe_insert(data_path="scale", frame=72)
india_text.scale = (1.0, 1.0, 1.0)
india_text.keyframe_insert(data_path="scale", frame=96)

# Set bezier interpolation for smooth motion
for obj in [trigun_text, innovations_text, meta_text, india_text]:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.easing = 'EASE_IN_OUT'

print("Step 3 DONE: Text objects created with animation")
"""

# ============================================================
# STEP 4: God ray beam lighting
# ============================================================
step4_code = r"""
import bpy
import math

# --- God Ray Beam 1: Main spotlight from above-right ---
bpy.ops.object.light_add(type='SPOT', location=(3, -2, 5))
god_ray1 = bpy.context.active_object
god_ray1.name = "god_ray_beam_1"
god_ray1.data.energy = 2000
god_ray1.data.color = (1.0, 0.9, 0.7)  # Warm golden
god_ray1.data.spot_size = math.radians(35)
god_ray1.data.spot_blend = 0.5
god_ray1.data.shadow_soft_size = 0.5
god_ray1.data.use_shadow = True
if hasattr(god_ray1.data, 'use_volumetric_shadow'):
    god_ray1.data.use_volumetric_shadow = True

# Point at Meta Quest text area
constraint = god_ray1.constraints.new('TRACK_TO')
constraint.target = bpy.data.objects.get("MetaQuest_Text")
constraint.track_axis = 'TRACK_NEGATIVE_Z'
constraint.up_axis = 'UP_Y'

# --- God Ray Beam 2: Accent from left ---
bpy.ops.object.light_add(type='SPOT', location=(-4, -1, 4))
god_ray2 = bpy.context.active_object
god_ray2.name = "god_ray_beam_2"
god_ray2.data.energy = 1200
god_ray2.data.color = (0.5, 0.7, 1.0)  # Cool blue
god_ray2.data.spot_size = math.radians(25)
god_ray2.data.spot_blend = 0.7
god_ray2.data.use_shadow = True

constraint2 = god_ray2.constraints.new('TRACK_TO')
constraint2.target = bpy.data.objects.get("TrigunAI_Text")
constraint2.track_axis = 'TRACK_NEGATIVE_Z'
constraint2.up_axis = 'UP_Y'

# --- God Ray Beam 3: Rim/back light ---
bpy.ops.object.light_add(type='SPOT', location=(0, 3, 3))
god_ray3 = bpy.context.active_object
god_ray3.name = "god_ray_beam_3"
god_ray3.data.energy = 800
god_ray3.data.color = (0.3, 0.5, 1.0)  # Deep blue
god_ray3.data.spot_size = math.radians(45)
god_ray3.data.spot_blend = 0.8

# Ambient fill light
bpy.ops.object.light_add(type='AREA', location=(0, -3, 2))
fill_light = bpy.context.active_object
fill_light.name = "fill_light"
fill_light.data.energy = 200
fill_light.data.color = (0.6, 0.65, 0.8)
fill_light.data.size = 8

# Animate god rays: sweep in (frame 36-72)
scene = bpy.context.scene

# God ray 1 energy animation - ramp up when Meta Quest appears
god_ray1.data.energy = 0
god_ray1.data.keyframe_insert(data_path="energy", frame=1)
god_ray1.data.energy = 0
god_ray1.data.keyframe_insert(data_path="energy", frame=42)
god_ray1.data.energy = 2000
god_ray1.data.keyframe_insert(data_path="energy", frame=60)

# God ray 2 energy animation
god_ray2.data.energy = 0
god_ray2.data.keyframe_insert(data_path="energy", frame=1)
god_ray2.data.energy = 1200
god_ray2.data.keyframe_insert(data_path="energy", frame=30)

# Subtle rotation animation on god ray 1
god_ray1.rotation_euler = (math.radians(-60), math.radians(10), math.radians(20))
god_ray1.keyframe_insert(data_path="rotation_euler", frame=42)
god_ray1.rotation_euler = (math.radians(-55), math.radians(5), math.radians(15))
god_ray1.keyframe_insert(data_path="rotation_euler", frame=120)

# Add volumetric world fog for visible god rays
world = bpy.context.scene.world
if world and world.use_nodes:
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    # Add volume scatter for volumetric lighting
    vol_scatter = nodes.new('ShaderNodeVolumeScatter')
    vol_scatter.location = (0, -300)
    vol_scatter.inputs['Color'].default_value = (0.8, 0.85, 1.0, 1.0)
    vol_scatter.inputs['Density'].default_value = 0.02

    output_node = None
    for node in nodes:
        if node.type == 'OUTPUT_WORLD':
            output_node = node
            break

    if output_node:
        links.new(vol_scatter.outputs['Volume'], output_node.inputs['Volume'])

print("Step 4 DONE: God ray beams created with volumetric lighting")
"""

# ============================================================
# STEP 5: Particle mote swarm for sparkle effect
# ============================================================
step5_code = r"""
import bpy
import math

# Create emitter plane (invisible) near "Built in India" text
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -1.5))
emitter = bpy.context.active_object
emitter.name = "particle_mote_emitter"
emitter.hide_render = True

# Particle system
mod = emitter.modifiers.new(name="ParticleMotes", type='PARTICLE_SYSTEM')
ps = emitter.particle_systems[0]
settings = ps.settings
settings.name = "MoteSettings"

settings.count = 300
settings.frame_start = 1
settings.frame_end = 100
settings.lifetime = 80
settings.emit_from = 'FACE'
settings.distribution = 'RAND'

# Physics
settings.physics_type = 'NEWTON'
settings.normal_factor = 0.3
settings.factor_random = 0.8
settings.brownian_factor = 0.5
settings.damping = 0.05

# Render as halos/small objects
settings.render_type = 'HALO'
settings.particle_size = 0.03

# Display
settings.display_size = 0.03
settings.display_method = 'DOT'

# Create sparkle material for particles
mat_sparkle = bpy.data.materials.new(name="SparkleParticle")
mat_sparkle.use_nodes = True
sn = mat_sparkle.node_tree.nodes
sl = mat_sparkle.node_tree.links
sn.clear()

output = sn.new('ShaderNodeOutputMaterial')
output.location = (400, 0)

emission = sn.new('ShaderNodeEmission')
emission.location = (200, 0)
emission.inputs['Color'].default_value = (1.0, 0.85, 0.4, 1.0)  # Golden sparkle
emission.inputs['Strength'].default_value = 15.0

transparent = sn.new('ShaderNodeBsdfTransparent')
transparent.location = (200, -150)

mix = sn.new('ShaderNodeMixShader')
mix.location = (350, 0)
mix.inputs['Fac'].default_value = 0.5

sl.new(emission.outputs['Emission'], mix.inputs[1])
sl.new(transparent.outputs['BSDF'], mix.inputs[2])
sl.new(mix.outputs['Shader'], output.inputs['Surface'])

settings.material_slot = 'DUMMY'

# Also add material to emitter
if len(emitter.data.materials) == 0:
    emitter.data.materials.append(mat_sparkle)
else:
    emitter.data.materials[0] = mat_sparkle

# --- Second emitter: surrounding sparkle field ---
bpy.ops.mesh.primitive_ico_sphere_add(radius=4, subdivisions=2, location=(0, 0, 0))
emitter2 = bpy.context.active_object
emitter2.name = "particle_field_emitter"
emitter2.hide_render = True
# Make wireframe display only
emitter2.display_type = 'WIRE'

mod2 = emitter2.modifiers.new(name="FieldMotes", type='PARTICLE_SYSTEM')
ps2 = emitter2.particle_systems[0]
settings2 = ps2.settings
settings2.name = "FieldMoteSettings"

settings2.count = 150
settings2.frame_start = 1
settings2.frame_end = 80
settings2.lifetime = 120
settings2.emit_from = 'FACE'
settings2.normal_factor = -0.1  # Inward drift
settings2.factor_random = 0.3
settings2.brownian_factor = 0.3

settings2.render_type = 'HALO'
settings2.particle_size = 0.02

# Blue-white sparkle material for field particles
mat_field = bpy.data.materials.new(name="FieldSparkle")
mat_field.use_nodes = True
fn = mat_field.node_tree.nodes
fl = mat_field.node_tree.links
fn.clear()

output_f = fn.new('ShaderNodeOutputMaterial')
output_f.location = (400, 0)
emit_f = fn.new('ShaderNodeEmission')
emit_f.location = (200, 0)
emit_f.inputs['Color'].default_value = (0.5, 0.7, 1.0, 1.0)  # Blue sparkle
emit_f.inputs['Strength'].default_value = 10.0
fl.new(emit_f.outputs['Emission'], output_f.inputs['Surface'])

if len(emitter2.data.materials) == 0:
    emitter2.data.materials.append(mat_field)
else:
    emitter2.data.materials[0] = mat_field

print("Step 5 DONE: Particle mote swarms created")
"""

# ============================================================
# STEP 6: Camera setup and final adjustments
# ============================================================
step6_code = r"""
import bpy
import math

# Add camera
bpy.ops.object.camera_add(location=(0, -8, 0.5))
camera = bpy.context.active_object
camera.name = "IntroCamera"
camera.rotation_euler = (math.radians(90), 0, 0)

# Camera settings
camera.data.lens = 50
camera.data.dof.use_dof = True
camera.data.dof.aperture_fstop = 2.8
camera.data.dof.focus_distance = 8.0

# Set as active camera
bpy.context.scene.camera = camera

# Subtle camera dolly: push in slightly over 5 seconds
camera.location = (0, -9, 0.5)
camera.keyframe_insert(data_path="location", frame=1)
camera.location = (0, -7.5, 0.3)
camera.keyframe_insert(data_path="location", frame=120)

# Smooth interpolation
if camera.animation_data and camera.animation_data.action:
    for fc in camera.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing = 'EASE_IN_OUT'

# Set frame to 1
bpy.context.scene.frame_set(1)

# Final scene summary
objects = [obj.name for obj in bpy.data.objects]
print(f"Step 6 DONE: Camera set up. Scene objects: {objects}")
print("TrigunAI Logo Intro scene is COMPLETE!")
print(f"Frame range: 1-120 (5 seconds at 24fps)")
print(f"Resolution: 1920x1080")
"""


# ============================================================
# MAIN EXECUTION
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("  TrigunAI Logo Intro Scene Builder")
    print("  Building 0-5s intro in Blender via MCP")
    print("="*60)

    steps = [
        (step1_code, "Step 1: Clear scene + Cosmic skybox"),
        (step2_code, "Step 2: Golden glow_orb with pulsing"),
        (step3_code, "Step 3: Text objects (TrigunAI, Meta Quest, Built in India)"),
        (step4_code, "Step 4: God ray beam lighting + volumetrics"),
        (step5_code, "Step 5: Particle mote sparkle swarms"),
        (step6_code, "Step 6: Camera setup + final adjustments"),
    ]

    for code, desc in steps:
        result = send_command(code, desc)
        if result is None:
            print(f"\n  FAILED at: {desc}")
            print("  Check Blender MCP connection on port 9876")
            sys.exit(1)
        time.sleep(0.5)  # Brief pause between steps

    print("\n" + "="*60)
    print("  BUILD COMPLETE!")
    print("  Open Blender and press Space to preview animation")
    print("="*60)
