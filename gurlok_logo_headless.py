"""
GURLOK — Sacred Temple Logo
South Indian gopuram/shikhara style — gold on deep teal
Headless Blender + Cycles/Metal GPU
All deliverables: 2K dark, 2K transparent, 512 icon, animation frames
"""
import bpy, bmesh, math, os
from mathutils import Euler, Vector

OUT       = os.path.expanduser('~/Documents/Blender-Antigravity/gurlok-logo-output/')
FRAMES    = OUT + 'frames/'
os.makedirs(OUT, exist_ok=True)
os.makedirs(FRAMES, exist_ok=True)

# ── Clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in [bpy.data.materials, bpy.data.meshes, bpy.data.curves,
          bpy.data.lights, bpy.data.cameras]:
    for item in list(d): d.remove(item)

scene = bpy.context.scene

# ── Cycles + Metal GPU ────────────────────────────────────────────────────────
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'
prefs.get_devices()
for dev in prefs.devices:
    dev.use = True
    print(f"  GPU: {dev.name}")
scene.cycles.device         = 'GPU'
scene.cycles.samples        = 128
scene.cycles.use_denoising  = True
scene.cycles.denoiser       = 'OPENIMAGEDENOISE'

scene.frame_start = 1
scene.frame_end   = 120
scene.render.fps  = 24

# ── Materials ─────────────────────────────────────────────────────────────────
GOLD_BASE  = (0.85, 0.52, 0.06)
GOLD_LIGHT = (0.98, 0.78, 0.22)
GOLD_DARK  = (0.55, 0.30, 0.02)
ARCH_DARK  = (0.10, 0.05, 0.01)
TEXT_GOLD  = (0.98, 0.75, 0.18)

def make_mat(name, base, metallic=0.95, roughness=0.10,
             emit=None, emit_str=0.0, coat=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    pbr = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(pbr.outputs['BSDF'], out.inputs['Surface'])
    pbr.inputs['Base Color'].default_value    = (*base, 1)
    pbr.inputs['Metallic'].default_value       = metallic
    pbr.inputs['Roughness'].default_value      = roughness
    pbr.inputs['Coat Weight'].default_value    = coat
    pbr.inputs['Coat Roughness'].default_value = 0.05
    if emit and emit_str > 0:
        pbr.inputs['Emission Color'].default_value    = (*emit, 1)
        pbr.inputs['Emission Strength'].default_value = emit_str
    return mat

mat_gold  = make_mat('Gold',      GOLD_BASE,  emit=GOLD_LIGHT, emit_str=1.8)
mat_light = make_mat('GoldLight', GOLD_LIGHT, roughness=0.07, emit=GOLD_LIGHT, emit_str=1.2)
mat_dark  = make_mat('GoldDark',  GOLD_DARK,  emit=GOLD_DARK,  emit_str=0.5)
mat_arch  = make_mat('ArchDark',  ARCH_DARK,  metallic=0.20,   roughness=0.80)
mat_text  = make_mat('Text',      TEXT_GOLD,  metallic=0.90,   roughness=0.08,
                     emit=TEXT_GOLD, emit_str=2.0)
mat_sub   = make_mat('Sub',       GOLD_BASE,  metallic=0.75,   roughness=0.20,
                     emit=GOLD_BASE, emit_str=0.7)

def smooth(obj):
    for p in obj.data.polygons: p.use_smooth = True
    obj.data.update()

# ── Arch shape builder ────────────────────────────────────────────────────────
def make_arch_mesh(name, aw, ah, depth=0.08):
    """Arch = rectangle body + semicircle top, extruded"""
    bm    = bmesh.new()
    hw    = aw / 2
    ar    = aw / 2             # semicircle radius = half width
    rh    = ah - ar            # rectangle height portion
    n_arc = 10

    profile = []
    profile.append((-hw, 0))                # bottom-left
    profile.append(( hw, 0))                # bottom-right
    profile.append(( hw, rh))               # right up to arch spring
    for i in range(n_arc + 1):              # semicircle left→right
        a = math.pi - math.pi * i / n_arc
        profile.append((ar * math.cos(a), rh + ar * math.sin(a)))
    profile.append((-hw, rh))               # left back down

    front = [bm.verts.new((x, 0,     z)) for x, z in profile]
    back  = [bm.verts.new((x, depth, z)) for x, z in profile]
    bm.verts.ensure_lookup_table()

    n = len(front)
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(n):
        bm.faces.new([front[i], front[(i+1)%n], back[(i+1)%n], back[i]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + '_m')
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    smooth(obj)
    return obj

# ── Temple tier data ──────────────────────────────────────────────────────────
#   (width, depth, height, n_niches)
TIERS = [
    (2.40, 1.80, 0.42, 3),   # 0 — entrance level
    (2.08, 1.55, 0.32, 3),   # 1
    (1.80, 1.32, 0.27, 3),   # 2
    (1.52, 1.12, 0.23, 2),   # 3
    (1.27, 0.94, 0.19, 2),   # 4
    (1.04, 0.76, 0.15, 1),   # 5
    (0.82, 0.60, 0.12, 1),   # 6
    (0.62, 0.45, 0.09, 1),   # 7 — near top
]

CORNICE_H   = 0.045
all_objects = []

z = 0.0

# ── Base slab ─────────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.08))
base = bpy.context.active_object; base.name = 'Base_Slab'
base.scale = (1.45, 1.10, 0.08)
bpy.ops.object.transform_apply(scale=True)
base.data.materials.append(mat_dark); smooth(base)
all_objects.append(base)

# ── Tiers ─────────────────────────────────────────────────────────────────────
for idx, (w, d, h, n_niches) in enumerate(TIERS):
    # Cornice ledge (except before first tier)
    if idx > 0:
        prev_w, prev_d = TIERS[idx-1][0], TIERS[idx-1][1]
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + CORNICE_H/2))
        corn = bpy.context.active_object; corn.name = f'Corn_{idx}'
        corn.scale = ((prev_w/2 + 0.055), (prev_d/2 + 0.055), CORNICE_H/2)
        bpy.ops.object.transform_apply(scale=True)
        corn.data.materials.append(mat_light); smooth(corn)
        all_objects.append(corn)
        z += CORNICE_H

    # Main tier box
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + h/2))
    tier = bpy.context.active_object; tier.name = f'Tier_{idx}'
    tier.scale = (w/2, d/2, h/2)
    bpy.ops.object.transform_apply(scale=True)
    # Bevel for soft edges
    bev = tier.modifiers.new('Bev', 'BEVEL')
    bev.width = 0.018; bev.segments = 2; bev.limit_method = 'ANGLE'
    bev.angle_limit = math.radians(60)
    tier.data.materials.append(mat_gold); smooth(tier)
    all_objects.append(tier)

    # ── Arch niches on front face ─────────────────────────────────────────────
    # Use the entrance arch (larger) only on bottom tier
    if idx == 0:
        # Single large entrance arch
        arch_w = 0.34
        arch_h = h * 0.80
        ao     = make_arch_mesh(f'Arch_Entrance', arch_w, arch_h, depth=0.07)
        ao.location = (0, d/2 - 0.01, z + 0.02)
        ao.data.materials.append(mat_arch)
        all_objects.append(ao)
    else:
        # Small decorative niches
        arch_w    = min(0.20, w / (n_niches + 1) * 0.65)
        arch_h    = min(h * 0.72, arch_w * 1.4)
        spacing   = w / (n_niches + 1)
        for j in range(n_niches):
            nx = -w/2 + spacing * (j + 1)
            ao = make_arch_mesh(f'Arch_{idx}_{j}', arch_w, arch_h, depth=0.05)
            ao.location = (nx, d/2 - 0.01, z + 0.03)
            ao.data.materials.append(mat_arch)
            all_objects.append(ao)

    z += h

tier_top = z

# ── Kalasha (finial stack) ────────────────────────────────────────────────────
# Neck disc
bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=0.08, location=(0,0, z+0.04))
neck_disc = bpy.context.active_object; neck_disc.name = 'Kala_NeckDisc'
neck_disc.data.materials.append(mat_light); smooth(neck_disc)
z += 0.08

# Neck cylinder narrow
bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=0.14, location=(0,0, z+0.07))
neck = bpy.context.active_object; neck.name = 'Kala_Neck'
neck.data.materials.append(mat_gold); smooth(neck)
z += 0.14

# Amalakas (ribbed rings) — 2 stacked discs
for ri, (r, h2) in enumerate([(0.13,0.04),(0.10,0.035)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h2, location=(0,0, z+h2/2))
    am = bpy.context.active_object; am.name = f'Amalaka_{ri}'
    am.data.materials.append(mat_light); smooth(am)
    z += h2 + 0.01

# Main dome (ganda)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0,0, z+0.12), segments=32, ring_count=16)
dome = bpy.context.active_object; dome.name = 'Kala_Dome'
dome.scale.z = 1.10
bpy.ops.object.transform_apply(scale=True)
dome.data.materials.append(mat_light); smooth(dome)
z += 0.24

# Finial sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0,0, z+0.06), segments=16, ring_count=8)
finial = bpy.context.active_object; finial.name = 'Kala_Finial'
finial.data.materials.append(mat_light); smooth(finial)
z += 0.14

temple_top = z
temple_center_z = (tier_top + 0) / 2   # visual center of temple body

print(f"Temple: base=0  tiers_top={tier_top:.2f}  total_top={temple_top:.2f}")

# ── Text: GURLOK ─────────────────────────────────────────────────────────────
bpy.ops.object.text_add(location=(0, -1.20, -0.32))
tx1 = bpy.context.active_object; tx1.name = 'Text_Gurlok'
tx1.data.body            = 'GURLOK'
tx1.data.align_x         = 'CENTER'
tx1.data.size            = 0.50
tx1.data.extrude         = 0.038
tx1.data.space_character = 1.20
tx1.data.materials.append(mat_text)

bpy.ops.object.text_add(location=(0, -1.20, -0.82))
tx2 = bpy.context.active_object; tx2.name = 'Text_Sub'
tx2.data.body            = 'Sacred Space  ·  Trigun Studio'
tx2.data.align_x         = 'CENTER'
tx2.data.size            = 0.115
tx2.data.extrude         = 0.008
tx2.data.space_character = 1.30
tx2.data.materials.append(mat_sub)

# ── Lighting ──────────────────────────────────────────────────────────────────
tc = temple_center_z + 0.8    # approx visual centre height

def add_light(lt, loc, energy, color, name, sz=None, ss=None):
    bpy.ops.object.light_add(type=lt, location=loc)
    l = bpy.context.active_object; l.name = name
    l.data.energy = energy; l.data.color = color
    if sz: l.data.size = sz
    if ss: l.data.spot_size = math.radians(ss)
    return l

# Warm golden key from top-left-front
add_light('AREA',  (-3.0, -3.5, tc+3.5), 1400, (1.00, 0.85, 0.50), 'Key',  sz=4)
# Cool teal fill from right (mirrors bg)
add_light('AREA',  ( 4.0,  2.0, tc+1.0), 500,  (0.35, 0.70, 1.00), 'Fill', sz=5)
# Warm back-rim
add_light('SPOT',  ( 0.0,  5.0, tc+5.0), 900,  (1.00, 0.90, 0.55), 'Rim',  ss=35)
# Temple floor bounce
add_light('AREA',  ( 0.0, -0.5, -0.30),  350,  (1.00, 0.78, 0.30), 'Bounce', sz=3)
# Tip glow — lights up the kalasha
add_light('POINT', ( 0.0,  0.0, temple_top-0.1), 200, (1.0, 0.9, 0.5), 'TipGlow')

# ── Camera ────────────────────────────────────────────────────────────────────
cam_target_z = tier_top * 0.42    # slightly below center for better composition
bpy.ops.object.camera_add(location=(0, -7.5, cam_target_z))
cam = bpy.context.active_object; cam.name = 'Cam'
cam.data.type  = 'PERSP'
cam.data.lens  = 90
cam.rotation_euler = Euler((math.radians(90), 0, 0), 'XYZ')
scene.camera = cam

# ── World: deep teal-navy radial gradient ─────────────────────────────────────
world = scene.world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()

bg_node   = wn.new('ShaderNodeBackground')
mix_rgb   = wn.new('ShaderNodeMixRGB')
tc_node   = wn.new('ShaderNodeTexCoord')
grad_node = wn.new('ShaderNodeTexGradient')
map_node  = wn.new('ShaderNodeMapping')
ramp      = wn.new('ShaderNodeValToRGB')
out_node  = wn.new('ShaderNodeOutputWorld')

grad_node.gradient_type = 'SPHERICAL'
map_node.inputs['Scale'].default_value = (0.6, 0.6, 0.6)

# Center: rich teal  |  Edge: deep navy-black
ramp.color_ramp.elements[0].position = 0.25
ramp.color_ramp.elements[0].color    = (0.018, 0.160, 0.270, 1)  # teal centre
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[1].color    = (0.003, 0.025, 0.060, 1)  # dark navy edge

wl.new(tc_node.outputs['Generated'], map_node.inputs['Vector'])
wl.new(map_node.outputs['Vector'],   grad_node.inputs['Vector'])
wl.new(grad_node.outputs['Color'],   ramp.inputs['Fac'])
wl.new(ramp.outputs['Color'],        bg_node.inputs['Color'])
wl.new(bg_node.outputs['Background'],out_node.inputs['Surface'])
bg_node.inputs['Strength'].default_value = 1.2

# ── Compositor: bloom ─────────────────────────────────────────────────────────
scene.use_nodes = True; tree = scene.node_tree; tree.nodes.clear()
rl    = tree.nodes.new('CompositorNodeRLayers')
bloom = tree.nodes.new('CompositorNodeGlare')
comp  = tree.nodes.new('CompositorNodeComposite')
bloom.glare_type = 'BLOOM'; bloom.threshold = 0.65
bloom.size = 7;  bloom.mix = 0.60
tree.links.new(rl.outputs['Image'],    bloom.inputs['Image'])
tree.links.new(bloom.outputs['Image'], comp.inputs['Image'])

# ── Camera orbit animation (120 frames = 5 sec loop) ─────────────────────────
orbit_r = 7.5
orbit_h = cam_target_z
for frame in range(1, 122):
    t     = (frame - 1) / 120
    angle = 2 * math.pi * t
    cx    = orbit_r * math.sin(angle)
    cy    = -orbit_r * math.cos(angle)
    cam.location = (cx, cy, orbit_h)
    # Point camera at temple centre
    dx, dy, dz = -cx, -cy, tier_top*0.42 - orbit_h
    yaw   = math.atan2(dx, -dy)
    pitch = math.atan2(dz, math.sqrt(dx**2+dy**2))
    cam.rotation_euler = Euler((math.pi/2 - pitch, 0, yaw), 'XYZ')
    cam.keyframe_insert('location',       frame=frame)
    cam.keyframe_insert('rotation_euler', frame=frame)

for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

print("Scene built. Starting renders...")
print(f"  Temple height: {temple_top:.2f}")
print(f"  Camera target z: {cam_target_z:.2f}")

# ═════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 1 — 2K Dark background still
# ═════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent   = False
scene.render.resolution_x       = 2048
scene.render.resolution_y       = 2048
scene.render.image_settings.file_format  = 'PNG'
scene.render.image_settings.color_mode   = 'RGB'
scene.render.image_settings.compression  = 15
scene.cycles.samples = 256   # high quality for stills
scene.frame_set(1)
scene.render.filepath = OUT + 'gurlok_2k_dark.png'
bpy.ops.render.render(write_still=True)
print("✓ gurlok_2k_dark.png")

# ═════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 2 — 2K Transparent PNG (for Figma, print)
# ═════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent  = True
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = OUT + 'gurlok_2k_transparent.png'
bpy.ops.render.render(write_still=True)
print("✓ gurlok_2k_transparent.png")

# ═════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 3 — 512px Icon (tight crop, symbol only)
# ═════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent  = False
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_x = 512
scene.render.resolution_y = 512
# Zoom tighter — just the temple mark
saved_loc = cam.location.copy()
saved_rot = cam.rotation_euler.copy()
cam.location = (0, -5.5, tier_top * 0.52)
cam.rotation_euler = Euler((math.radians(90), 0, 0), 'XYZ')
cam.data.lens = 100
scene.render.filepath = OUT + 'gurlok_512_icon.png'
bpy.ops.render.render(write_still=True)
print("✓ gurlok_512_icon.png")
# Restore camera
cam.location = saved_loc
cam.rotation_euler = saved_rot
cam.data.lens = 90

# ═════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 4 — Animation frames (camera orbit, 1080x1080, 120 frames)
# ═════════════════════════════════════════════════════════════════════════════
scene.cycles.samples  = 48   # faster for animation
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.image_settings.color_mode   = 'RGB'
scene.render.image_settings.compression  = 15
scene.render.filepath = FRAMES + 'frame_'
bpy.ops.render.render(animation=True)
print("✓ Animation frames done")

# ═════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 5 — Save .blend
# ═════════════════════════════════════════════════════════════════════════════
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'gurlok_logo.blend')
print("✓ gurlok_logo.blend saved")

print("\n══════════════════════════════")
print("  ALL RENDERS COMPLETE")
print(f"  Output: {OUT}")
print("══════════════════════════════")
