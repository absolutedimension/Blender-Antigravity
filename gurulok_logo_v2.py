"""
GURULOK — Sacred Temple Logo  v2  (premium, fixed)
South Indian gopuram · gold on deep teal
Headless Blender + Cycles/Metal GPU

Fixes over v1:
  • Correct spelling: GURULOK
  • Text rotated to face camera  (was edge-on / invisible)
  • No full orbit → gentle sway animation + sweeping light
  • Animated gold shimmer & key-light pulse
  • World bg strength lowered → no blue cast on stills
  • Camera framing corrected (65 mm, temple + text both in frame)
  • Bottom text: "A TrigunAI Innovations product"
"""
import bpy, bmesh, math, os
from mathutils import Euler, Vector

OUT    = os.path.expanduser('~/Documents/Blender-Antigravity/gurulok-logo-output/')
FRAMES = OUT + 'frames/'
os.makedirs(OUT,    exist_ok=True)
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
scene.cycles.device        = 'GPU'
scene.cycles.samples       = 128
scene.cycles.use_denoising = True
scene.cycles.denoiser      = 'OPENIMAGEDENOISE'

scene.frame_start = 1
scene.frame_end   = 120
scene.render.fps  = 24

# ── Brand colours ─────────────────────────────────────────────────────────────
GOLD_BASE  = (0.85, 0.52, 0.06)
GOLD_LIGHT = (0.98, 0.78, 0.22)
GOLD_DARK  = (0.55, 0.30, 0.02)
ARCH_DARK  = (0.08, 0.04, 0.01)
TEXT_GOLD  = (1.00, 0.82, 0.22)

# ── Material factory ──────────────────────────────────────────────────────────
def make_mat(name, base, metallic=0.95, roughness=0.09,
             emit=None, emit_str=0.0, coat=0.55):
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
    pbr.inputs['Coat Roughness'].default_value = 0.04
    if emit and emit_str > 0:
        pbr.inputs['Emission Color'].default_value    = (*emit, 1)
        pbr.inputs['Emission Strength'].default_value = emit_str
    return mat

mat_gold  = make_mat('Gold',      GOLD_BASE,  roughness=0.08, emit=GOLD_LIGHT, emit_str=2.0)
mat_light = make_mat('GoldLight', GOLD_LIGHT, roughness=0.05, emit=GOLD_LIGHT, emit_str=3.5, coat=0.7)
mat_dark  = make_mat('GoldDark',  GOLD_DARK,  roughness=0.15, emit=GOLD_DARK,  emit_str=0.6)
mat_arch  = make_mat('ArchDark',  ARCH_DARK,  metallic=0.15,  roughness=0.85)
mat_text  = make_mat('Text',      TEXT_GOLD,  roughness=0.06, emit=TEXT_GOLD,  emit_str=2.5, coat=0.8)
mat_sub   = make_mat('Sub',       GOLD_BASE,  roughness=0.18, emit=GOLD_BASE,  emit_str=1.0)

def smooth(obj):
    for p in obj.data.polygons: p.use_smooth = True
    obj.data.update()

# ── Arch shape ────────────────────────────────────────────────────────────────
def make_arch_mesh(name, aw, ah, depth=0.08):
    bm   = bmesh.new()
    hw   = aw / 2
    ar   = aw / 2
    rh   = ah - ar
    narc = 12
    profile = [(-hw, 0), (hw, 0), (hw, rh)]
    for i in range(narc + 1):
        a = math.pi - math.pi * i / narc
        profile.append((ar * math.cos(a), rh + ar * math.sin(a)))
    profile.append((-hw, rh))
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
TIERS = [
    (2.40, 1.80, 0.42, 3),
    (2.08, 1.55, 0.32, 3),
    (1.80, 1.32, 0.27, 3),
    (1.52, 1.12, 0.23, 2),
    (1.27, 0.94, 0.19, 2),
    (1.04, 0.76, 0.15, 1),
    (0.82, 0.60, 0.12, 1),
    (0.62, 0.45, 0.09, 1),
]
CORNICE_H = 0.045

z = 0.0

# Base slab
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.10))
base = bpy.context.active_object; base.name = 'Base_Slab'
base.scale = (1.45, 1.10, 0.10)
bpy.ops.object.transform_apply(scale=True)
base.data.materials.append(mat_dark); smooth(base)

# Tiers
tier_objs = []
for idx, (w, d, h, n_niches) in enumerate(TIERS):
    if idx > 0:
        prev_w, prev_d = TIERS[idx-1][0], TIERS[idx-1][1]
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + CORNICE_H/2))
        corn = bpy.context.active_object; corn.name = f'Corn_{idx}'
        corn.scale = (prev_w/2 + 0.06, prev_d/2 + 0.06, CORNICE_H/2)
        bpy.ops.object.transform_apply(scale=True)
        corn.data.materials.append(mat_light); smooth(corn)
        z += CORNICE_H

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + h/2))
    tier = bpy.context.active_object; tier.name = f'Tier_{idx}'
    tier.scale = (w/2, d/2, h/2)
    bpy.ops.object.transform_apply(scale=True)
    bev = tier.modifiers.new('Bev', 'BEVEL')
    bev.width = 0.015; bev.segments = 2; bev.limit_method = 'ANGLE'
    bev.angle_limit = math.radians(60)
    tier.data.materials.append(mat_gold); smooth(tier)
    tier_objs.append(tier)

    # Arches — face front (-Y direction of tier)
    if idx == 0:
        ao = make_arch_mesh('Arch_Entrance', 0.36, h * 0.82, depth=0.07)
        # Front face of tier 0 is at y = -d/2 = -0.90
        ao.location = (-0.18, -d/2 - 0.005, z + 0.02)
        ao.data.materials.append(mat_arch)
    else:
        arch_w  = min(0.19, w / (n_niches + 1) * 0.60)
        arch_h  = min(h * 0.72, arch_w * 1.4)
        spacing = w / (n_niches + 1)
        for j in range(n_niches):
            nx = -w/2 + spacing * (j + 1)
            ao = make_arch_mesh(f'Arch_{idx}_{j}', arch_w, arch_h, depth=0.05)
            ao.location = (nx - arch_w/2, -d/2 - 0.003, z + 0.03)
            ao.data.materials.append(mat_arch)

    z += h

tier_top = z
print(f"Tier top z = {tier_top:.3f}")

# ── Kalasha ───────────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.08, location=(0, 0, z + 0.04))
nd = bpy.context.active_object; nd.name = 'Kala_NeckDisc'
nd.data.materials.append(mat_light); smooth(nd)
z += 0.08

bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=0.16, location=(0, 0, z + 0.08))
nk = bpy.context.active_object; nk.name = 'Kala_Neck'
nk.data.materials.append(mat_gold); smooth(nk)
z += 0.16

for ri, (r, h2) in enumerate([(0.14, 0.045), (0.11, 0.038)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h2, location=(0, 0, z + h2/2))
    am = bpy.context.active_object; am.name = f'Amalaka_{ri}'
    am.data.materials.append(mat_light); smooth(am)
    z += h2 + 0.012

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(0, 0, z + 0.135),
                                      segments=32, ring_count=16)
dome = bpy.context.active_object; dome.name = 'Kala_Dome'
dome.scale.z = 1.12
bpy.ops.object.transform_apply(scale=True)
dome.data.materials.append(mat_light); smooth(dome)
z += 0.27

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=(0, 0, z + 0.065),
                                      segments=16, ring_count=8)
fin = bpy.context.active_object; fin.name = 'Kala_Finial'
fin.data.materials.append(mat_light); smooth(fin)
z += 0.15

temple_top = z
temple_mid  = tier_top * 0.50    # visual centre for camera target
print(f"Temple total height = {temple_top:.3f}  mid = {temple_mid:.3f}")

# ── Text  —  rotated to face camera (camera is at -Y, text must face -Y) ─────
# Default text_add: text lies in XY plane, face normal = +Z
# Rotating +90° around X maps +Z → -Y  → text face points toward -Y (camera)

def add_text_facing_cam(body, loc, size, extrude, spc, mat):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.active_object
    t.data.body            = body
    t.data.align_x         = 'CENTER'
    t.data.align_y         = 'CENTER'
    t.data.size            = size
    t.data.extrude         = extrude
    t.data.space_character = spc
    t.rotation_euler       = Euler((math.pi / 2, 0, 0), 'XYZ')  # ← KEY FIX
    t.data.materials.append(mat)
    return t

# Place text in front of temple, slightly below base
# Camera is at y≈-8 looking at y=0; temple front face at y≈-0.90
# Text at y=-1.20 puts it clearly in front of the structure
txt_main = add_text_facing_cam('GURULOK',
                                loc=(0, -1.20, -0.10),
                                size=0.52, extrude=0.042,
                                spc=1.20, mat=mat_text)

txt_sub  = add_text_facing_cam('A TrigunAI Innovations product',
                                loc=(0, -1.20, -0.56),
                                size=0.095, extrude=0.007,
                                spc=1.30, mat=mat_sub)

# ── Lights ────────────────────────────────────────────────────────────────────
tc = temple_mid + 0.5    # aim height for lights

def add_light(lt, loc, energy, color, name, sz=None, ss=None):
    bpy.ops.object.light_add(type=lt, location=loc)
    l = bpy.context.active_object; l.name = name
    l.data.energy = energy; l.data.color = color
    if sz: l.data.size = sz
    if ss: l.data.spot_size = math.radians(ss)
    return l

# Warm golden key — top-left-front
key  = add_light('AREA',  (-3.5, -4.0, tc+4.0), 2000, (1.00, 0.88, 0.55), 'Key',    sz=4)
# Cool teal fill — right side
fill = add_light('AREA',  ( 4.5,  1.5, tc+1.0),  600, (0.30, 0.65, 1.00), 'Fill',   sz=6)
# Warm rim backlight
rim  = add_light('SPOT',  ( 0.0,  5.5, tc+4.5),  900, (1.00, 0.85, 0.40), 'Rim',    ss=35)
# Floor bounce — makes gold base glow upward
bot  = add_light('AREA',  ( 0.0, -0.8, -0.40),   400, (1.00, 0.78, 0.30), 'Bounce', sz=3)
# Kalasha tip glow
tip  = add_light('POINT', ( 0.0,  0.0, temple_top - 0.05), 250,
                 (1.00, 0.95, 0.60), 'TipGlow')
# Text accent
tacc = add_light('AREA',  ( 0.0, -3.0, 0.20),   300, TEXT_GOLD, 'TextLight', sz=2)

# Sweeping spotlight — the "moving shadow" effect
sweep = add_light('SPOT', (4.5, -3.0, tc+4.0), 1500,
                  (1.00, 0.90, 0.45), 'Sweep', ss=30)
# Track sweep to temple center
empty_target = None
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, temple_mid))
empty_target = bpy.context.active_object; empty_target.name = 'SweepTarget'
ttc_c = sweep.constraints.new('TRACK_TO')
ttc_c.target = empty_target; ttc_c.track_axis = 'TRACK_NEGATIVE_Z'; ttc_c.up_axis = 'UP_Y'

# ── Camera ────────────────────────────────────────────────────────────────────
# 65mm lens at 8m gives ~29° FOV → at target z=1.5:
#   covers ±8*tan(14.5°) ≈ ±2.07 m  → z = 1.5 ± 2.07 = -0.57 … 3.57
#   temple top ≈ 3.3 just inside ✓  text bottom ≈ -0.55 just inside ✓
cam_target_z = 1.40
cam_y        = -8.0
cam_z        = cam_target_z + 0.8   # slightly above target → look slightly down

bpy.ops.object.camera_add(location=(0, cam_y, cam_z))
cam = bpy.context.active_object; cam.name = 'Cam'
cam.data.type = 'PERSP'
cam.data.lens = 65

# Track camera to a target empty so sway stays correctly aimed
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, cam_target_z))
cam_tgt = bpy.context.active_object; cam_tgt.name = 'CamTarget'
ttc2 = cam.constraints.new('TRACK_TO')
ttc2.target     = cam_tgt
ttc2.track_axis = 'TRACK_NEGATIVE_Z'
ttc2.up_axis    = 'UP_Y'

scene.camera = cam

# ── World: deep teal-navy, LOW strength to avoid blue cast ────────────────────
world = scene.world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
bg_nd  = wn.new('ShaderNodeBackground')
tc_nd  = wn.new('ShaderNodeTexCoord')
gd_nd  = wn.new('ShaderNodeTexGradient')
mp_nd  = wn.new('ShaderNodeMapping')
ramp   = wn.new('ShaderNodeValToRGB')
out_nd = wn.new('ShaderNodeOutputWorld')

gd_nd.gradient_type = 'SPHERICAL'
mp_nd.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
ramp.color_ramp.elements[0].position = 0.20
ramp.color_ramp.elements[0].color    = (0.012, 0.090, 0.170, 1)  # teal centre (darker)
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[1].color    = (0.002, 0.010, 0.030, 1)  # very dark edge

wl.new(tc_nd.outputs['Generated'], mp_nd.inputs['Vector'])
wl.new(mp_nd.outputs['Vector'],    gd_nd.inputs['Vector'])
wl.new(gd_nd.outputs['Color'],     ramp.inputs['Fac'])
wl.new(ramp.outputs['Color'],      bg_nd.inputs['Color'])
wl.new(bg_nd.outputs['Background'],out_nd.inputs['Surface'])
bg_nd.inputs['Strength'].default_value = 0.35   # ← was 1.2, now low so no blue cast

# ── Compositor: bloom + light streaks ─────────────────────────────────────────
scene.use_nodes = True; tree = scene.node_tree; tree.nodes.clear()
rl     = tree.nodes.new('CompositorNodeRLayers')
bloom  = tree.nodes.new('CompositorNodeGlare')
streak = tree.nodes.new('CompositorNodeGlare')
comp   = tree.nodes.new('CompositorNodeComposite')

bloom.glare_type  = 'BLOOM';   bloom.threshold  = 0.55; bloom.size = 7;  bloom.mix = 0.70
streak.glare_type = 'STREAKS'; streak.threshold = 1.50; streak.streaks = 4
streak.angle_offset = math.radians(20); streak.mix = 0.22; streak.fade = 0.90

tree.links.new(rl.outputs['Image'],     bloom.inputs['Image'])
tree.links.new(bloom.outputs['Image'],  streak.inputs['Image'])
tree.links.new(streak.outputs['Image'], comp.inputs['Image'])

# ── Animation ─────────────────────────────────────────────────────────────────
# 1. Camera gentle sway left→right (±22°) + slight Z drift
sway_keys = [
    (1,   0.0,  cam_y,       cam_z),
    (25, -1.85, cam_y - 0.2, cam_z + 0.1),
    (50,  0.0,  cam_y,       cam_z),
    (75,  1.85, cam_y - 0.2, cam_z + 0.1),
    (100, 0.0,  cam_y,       cam_z),
    (120, 0.0,  cam_y,       cam_z),
]
for fr, cx, cy, cz in sway_keys:
    cam.location = (cx, cy, cz)
    cam.keyframe_insert('location', frame=fr)

cam_ad = cam.animation_data
if cam_ad and cam_ad.action:
    for fc in cam_ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# 2. Sweeping spotlight orbit (full arc, front hemisphere only)
sweep_keys = [
    (1,    4.5, -3.0, tc+4.0),
    (20,   2.0, -5.0, tc+4.5),
    (45,  -2.0, -4.5, tc+4.0),
    (70,  -4.5, -2.0, tc+3.5),
    (95,  -2.0, -5.0, tc+4.5),
    (120,  4.5, -3.0, tc+4.0),
]
for fr, sx, sy, sz in sweep_keys:
    sweep.location = (sx, sy, sz)
    sweep.keyframe_insert('location', frame=fr)
sw_ad = sweep.animation_data
if sw_ad and sw_ad.action:
    for fc in sw_ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# 3. Key light energy pulse (gentle breathing effect)
key_energy_keys = [
    (1,   2000),
    (30,  2600),
    (55,  1800),
    (80,  2400),
    (105, 1900),
    (120, 2000),
]
for fr, en in key_energy_keys:
    key.data.energy = en
    key.data.keyframe_insert('energy', frame=fr)
# Light energy keyframes live on obj.DATA.animation_data, not obj.animation_data
ad = key.data.animation_data
if ad and ad.action:
    for fc in ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# 4. Gold shimmer: animate mat_light emission strength
pbr_nd = next((n for n in mat_light.node_tree.nodes
               if n.type == 'BSDF_PRINCIPLED'), None)
if pbr_nd:
    ei = pbr_nd.inputs['Emission Strength']
    shimmer = [(1,3.5),(18,6.0),(35,3.5),(52,5.5),(70,3.5),(88,6.5),(105,3.5),(120,3.5)]
    for fr, val in shimmer:
        ei.default_value = val
        ei.keyframe_insert('default_value', frame=fr)
    nt_ad = mat_light.node_tree.animation_data
    if nt_ad and nt_ad.action:
        for fc in nt_ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# 5. Tip glow pulse (kalasha sparkle)
tip_keys = [(1,250),(15,480),(30,250),(50,420),(68,250),(85,500),(100,250),(120,250)]
for fr, en in tip_keys:
    tip.data.energy = en
    tip.data.keyframe_insert('energy', frame=fr)
tip_ad = tip.data.animation_data
if tip_ad and tip_ad.action:
    for fc in tip_ad.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

print("Scene built. Rendering deliverables...")
print(f"  Temple top={temple_top:.2f}  cam target z={cam_target_z:.2f}")

# ═══════════════════════════════════════════════════════════════════════════════
# DELIVERABLES
# ═══════════════════════════════════════════════════════════════════════════════
scene.cycles.samples = 256
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.compression = 15
scene.frame_set(1)

# 1 — 2K Dark
scene.render.film_transparent         = False
scene.render.resolution_x             = 2048
scene.render.resolution_y             = 2048
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = OUT + 'gurulok_2k_dark.png'
bpy.ops.render.render(write_still=True)
print("✓ gurulok_2k_dark.png")

# 2 — 2K Transparent
scene.render.film_transparent          = True
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = OUT + 'gurulok_2k_transparent.png'
bpy.ops.render.render(write_still=True)
print("✓ gurulok_2k_transparent.png")

# 3 — 512 Icon (temple mark only, no text)
scene.render.film_transparent          = False
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_x = 512
scene.render.resolution_y = 512
saved_loc = tuple(cam.location)
saved_lens = cam.data.lens
cam.location = (0, -6.5, temple_mid + 1.0)
cam.data.lens = 90
scene.render.filepath = OUT + 'gurulok_512_icon.png'
bpy.ops.render.render(write_still=True)
print("✓ gurulok_512_icon.png")
cam.location = saved_loc
cam.data.lens = saved_lens

# 4 — Animation (120 frames, 1080×1080)
scene.cycles.samples               = 64
scene.render.resolution_x          = 1080
scene.render.resolution_y          = 1080
scene.render.film_transparent      = False
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = FRAMES + 'frame_'
bpy.ops.render.render(animation=True)
print("✓ Animation frames done")

# 5 — Save .blend
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'gurulok_logo.blend')
print("✓ gurulok_logo.blend saved")

print("\n══════════════════════════════════════")
print("  GURULOK — ALL RENDERS COMPLETE")
print(f"  Output: {OUT}")
print("══════════════════════════════════════")
