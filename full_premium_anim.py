"""
Full premium animation — careful single script.
Blender 4.5.3 LTS verified.
"""
import bpy, math, os

scene = bpy.context.scene

# ══════════════════════════════════════════════════════════════════════════════
# 1. CLEAN UP leftover animation data from any previous runs
# ══════════════════════════════════════════════════════════════════════════════
for obj in bpy.data.objects:
    if obj.animation_data:
        obj.animation_data_clear()
    for c in list(obj.constraints):
        obj.constraints.remove(c)
    # Unparent safely
    if obj.parent:
        mw = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = mw

scene.use_nodes = False   # reset compositor

# ══════════════════════════════════════════════════════════════════════════════
# 2. PREMIUM MATERIALS  (Fresnel rim glow + Thin Film + Coat)
# ══════════════════════════════════════════════════════════════════════════════
def premium_blade(mat_name, base, rim, metallic, rough, coat, film_thick):
    mat = bpy.data.materials.get(mat_name)
    if not mat: return
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    out = nodes.new('ShaderNodeOutputMaterial'); out.location = (600,  0)
    pb  = nodes.new('ShaderNodeBsdfPrincipled');  pb.location  = ( 0,  0)
    lw  = nodes.new('ShaderNodeLayerWeight');     lw.location  = (-400,-160)
    mr  = nodes.new('ShaderNodeMapRange');        mr.location  = (-200,-160)

    pb.inputs['Base Color'].default_value        = (*base, 1)
    pb.inputs['Metallic'].default_value          = metallic
    pb.inputs['Roughness'].default_value         = rough
    pb.inputs['Anisotropic'].default_value       = 0.50
    pb.inputs['Anisotropic Rotation'].default_value = 0.08
    pb.inputs['Coat Weight'].default_value       = coat
    pb.inputs['Coat Roughness'].default_value    = 0.05
    pb.inputs['Thin Film Thickness'].default_value = film_thick
    pb.inputs['Thin Film IOR'].default_value     = 1.50
    pb.inputs['Emission Color'].default_value    = (*rim, 1)

    lw.inputs['Blend'].default_value = 0.20       # rim tightness
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value   = 0.0
    mr.inputs['To Max'].default_value   = 1.8     # rim peak brightness

    links.new(lw.outputs['Facing'], mr.inputs['Value'])
    links.new(mr.outputs['Result'], pb.inputs['Emission Strength'])
    links.new(pb.outputs['BSDF'],   out.inputs['Surface'])

premium_blade('Navy',
    base=(0.02,0.08,0.42), rim=(0.15,0.45,1.00),
    metallic=0.90, rough=0.09, coat=0.70, film_thick=160)
premium_blade('LightBlue',
    base=(0.04,0.46,0.90), rim=(0.25,0.80,1.00),
    metallic=0.75, rough=0.11, coat=0.50, film_thick=200)
premium_blade('Gold',
    base=(0.82,0.60,0.03), rim=(1.00,0.88,0.22),
    metallic=0.96, rough=0.07, coat=0.80, film_thick=120)

def premium_text(mat_name, base, emit, emit_str):
    mat = bpy.data.materials.get(mat_name)
    if not mat: return
    mat.use_nodes = True
    nodes = mat.node_tree.nodes; links = mat.node_tree.links; nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    pb  = nodes.new('ShaderNodeBsdfPrincipled')
    pb.inputs['Base Color'].default_value       = (*base, 1)
    pb.inputs['Metallic'].default_value         = 0.82
    pb.inputs['Roughness'].default_value        = 0.10
    pb.inputs['Coat Weight'].default_value      = 0.55
    pb.inputs['Coat Roughness'].default_value   = 0.04
    pb.inputs['Emission Color'].default_value   = (*emit, 1)
    pb.inputs['Emission Strength'].default_value = emit_str
    links.new(pb.outputs['BSDF'], out.inputs['Surface'])

premium_text('TrigunMat', (0.02,0.07,0.40), (0.10,0.35,1.00), 0.50)
premium_text('AIMat',     (0.04,0.46,0.90), (0.20,0.70,1.00), 0.70)
for mn in ['Text_Innovations_mat', 'Text_Innovations']:
    premium_text(mn, (0.82,0.60,0.03), (1.00,0.88,0.20), 0.55)

# Circuit pulse drivers
def add_pulse_driver(mat_name, phase):
    mat = bpy.data.materials.get(mat_name)
    if not mat: return
    for n in mat.node_tree.nodes:
        if n.type == 'EMISSION':
            try:
                fc  = n.inputs['Strength'].driver_add('default_value')
                drv = fc.driver
                drv.type = 'SCRIPTED'
                drv.expression = f"0.8+2.0*(0.5+0.5*sin(frame*0.18+{phase:.3f}))"
            except: pass
            break

add_pulse_driver('NavyCircuit', 0.000)
add_pulse_driver('GoldCircuit', 2.094)
add_pulse_driver('BlueCircuit', 4.189)

# ══════════════════════════════════════════════════════════════════════════════
# 3. LIGHTS  (keep existing + enhance)
# ══════════════════════════════════════════════════════════════════════════════
# Boost existing area lights
for obj in bpy.data.objects:
    if obj.type == 'LIGHT' and obj.data.type == 'AREA':
        obj.data.energy = 350
    if obj.type == 'LIGHT' and obj.data.type == 'SPOT':
        obj.data.energy = 200

# Add a subtle blue rim from below
bpy.ops.object.light_add(type='AREA', location=(0, 0, -1.5))
floor_light = bpy.context.active_object
floor_light.name = 'FloorRim'
floor_light.data.energy = 60
floor_light.data.size   = 4.0
floor_light.data.color  = (0.3, 0.5, 1.0)

# ══════════════════════════════════════════════════════════════════════════════
# 4. WORLD — deep navy
# ══════════════════════════════════════════════════════════════════════════════
world = scene.world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; wn.clear()
wb = wn.new('ShaderNodeBackground'); wo = wn.new('ShaderNodeOutputWorld')
wb.inputs['Color'].default_value    = (0.01, 0.02, 0.07, 1.0)
wb.inputs['Strength'].default_value = 0.4
wl.new(wb.outputs['Background'], wo.inputs['Surface'])

# ══════════════════════════════════════════════════════════════════════════════
# 5. CAMERA — top-down ortho, locked
# ══════════════════════════════════════════════════════════════════════════════
cam = scene.camera
cam.data.type        = 'ORTHO'
cam.data.ortho_scale = 8.0
cam.location         = (0, 0, 12)
cam.rotation_euler   = (0, 0, 0)

# ══════════════════════════════════════════════════════════════════════════════
# 6. ANIMATION (240 frames, 24 fps)
# ══════════════════════════════════════════════════════════════════════════════
scene.frame_start = 1
scene.frame_end   = 240
scene.render.fps  = 24

def kf(obj, path, frame):
    obj.keyframe_insert(data_path=path, frame=frame)

def smooth_kf(obj, path):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if path in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.easing = 'EASE_IN_OUT'

# ── 6a. Blade assembly – each blade rises with 12-frame stagger ──────────
blade_data = [
    ('Blade_Navy',  0.06, 0),
    ('Blade_Gold',  0.03, 12),
    ('Blade_Blue',  0.0,  24),
]
for bname, final_z, delay in blade_data:
    obj = bpy.data.objects.get(bname)
    if not obj: continue

    scene.frame_set(1)
    obj.location.z = final_z - 5.0
    obj.scale      = (0.0, 0.0, 0.0)
    kf(obj, 'location', 1); kf(obj, 'scale', 1)

    arrive = 38 + delay
    scene.frame_set(arrive)
    obj.location.z = final_z + 0.20
    obj.scale      = (1.06, 1.06, 1.06)
    kf(obj, 'location', arrive); kf(obj, 'scale', arrive)

    settle = arrive + 10
    scene.frame_set(settle)
    obj.location.z = final_z
    obj.scale      = (1.0, 1.0, 1.0)
    kf(obj, 'location', settle); kf(obj, 'scale', settle)

# ── 6b. Base platform scale-in ────────────────────────────────────────────
base = bpy.data.objects.get('BasePlatform')
if base:
    scene.frame_set(1);  base.scale = (0,0,0); kf(base,'scale',1)
    scene.frame_set(32); base.scale = (1.05,1.05,1.05); kf(base,'scale',32)
    scene.frame_set(46); base.scale = (1,1,1); kf(base,'scale',46)

# ── 6c. Logo slow spin — pivot on Z ─────────────────────────────────────
# Spin all blades together using location-based Z rotation via individual
# keyframes (avoids empty/parent issues)
spin_objects = ['Blade_Navy','Blade_Gold','Blade_Blue','BasePlatform']
for fname, obj_name in [('CircuitDot', None)]:
    pass  # skip circuit dots for spin to avoid complexity

# We rotate every blade object around Z from frame 65→240
# Each blade stores its own local Z rotation
for bname, final_z, delay in blade_data:
    obj = bpy.data.objects.get(bname)
    if not obj: continue
    settle = 48 + delay

    scene.frame_set(settle)
    obj.rotation_euler.z = 0
    kf(obj, 'rotation_euler', settle)

    scene.frame_set(240)
    obj.rotation_euler.z = math.radians(90)
    kf(obj, 'rotation_euler', 240)

    # Linear interpolation = constant speed spin
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if 'rotation' in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'

# ── 6d. Text reveal ───────────────────────────────────────────────────────
text_items = [('Text_TrigunAI', 60, 88), ('Text_Innovations', 70, 95)]
for tname, f0, f1 in text_items:
    obj = bpy.data.objects.get(tname)
    if not obj: continue
    fz = obj.location.z

    scene.frame_set(f0)
    obj.location.z = fz - 2.0
    kf(obj, 'location', f0)

    scene.frame_set(f1)
    obj.location.z = fz
    kf(obj, 'location', f1)

    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BACK'
                kp.easing = 'EASE_OUT'

# ── 6e. Camera gentle zoom pulse (ortho_scale) ────────────────────────────
cam_kfs = [(1,9.5),(60,8.0),(140,7.8),(240,8.1)]
for fr, sc in cam_kfs:
    scene.frame_set(fr)
    cam.data.ortho_scale = sc
    cam.data.keyframe_insert('ortho_scale', frame=fr)

scene.frame_set(1)

# ══════════════════════════════════════════════════════════════════════════════
# 7. EEVEE NEXT settings
# ══════════════════════════════════════════════════════════════════════════════
scene.render.engine = 'BLENDER_EEVEE_NEXT'
eevee = scene.eevee
eevee.taa_render_samples      = 32
eevee.use_shadows             = True
eevee.shadow_resolution_scale = 1.0
eevee.use_gtao                = True
eevee.gtao_distance           = 0.6
eevee.use_raytracing          = True

# ══════════════════════════════════════════════════════════════════════════════
# 8. COMPOSITOR — bloom + mild vignette + chromatic abberation
# ══════════════════════════════════════════════════════════════════════════════
scene.use_nodes = True
tree = scene.node_tree; cn = tree.nodes; cl = tree.links; cn.clear()

rl     = cn.new('CompositorNodeRLayers');     rl.location    = (-800, 0)
bloom  = cn.new('CompositorNodeGlare');       bloom.location = (-580, 0)
bloom.glare_type  = 'BLOOM'
bloom.threshold   = 0.80    # higher = only very bright spots bloom
bloom.size        = 7
bloom.quality     = 'HIGH'
bloom.mix         = 0.12    # subtle

streak = cn.new('CompositorNodeGlare');       streak.location = (-360, 120)
streak.glare_type = 'STREAKS'
streak.threshold  = 1.5     # only tip apex gets streaks
streak.streaks    = 4
streak.angle_offset = 0.20
streak.size       = 5
streak.quality    = 'MEDIUM'
streak.mix        = 0.04

add_g  = cn.new('CompositorNodeMixRGB');      add_g.location  = (-130, 50)
add_g.blend_type = 'ADD'; add_g.inputs['Fac'].default_value = 0.5

# Mild vignette
ellipse = cn.new('CompositorNodeEllipseMask'); ellipse.location = (-130,-280)
ellipse.width = 0.85; ellipse.height = 0.85
blur_v  = cn.new('CompositorNodeBlur');        blur_v.location  = (70,-280)
blur_v.size_x = 80; blur_v.size_y = 80; blur_v.use_relative = False
inv_v   = cn.new('CompositorNodeInvert');      inv_v.location   = (270,-280)
mix_v   = cn.new('CompositorNodeMixRGB');      mix_v.location   = (370, 0)
mix_v.blend_type = 'MULTIPLY'
mix_v.inputs['Fac'].default_value = 0.55   # subtle vignette

# Chromatic aberration — very subtle
lens    = cn.new('CompositorNodeLensdist');    lens.location    = (570, 0)
lens.inputs['Distortion'].default_value   = -0.008
lens.inputs['Dispersion'].default_value   =  0.006

comp    = cn.new('CompositorNodeComposite');   comp.location   = (780, 0)
viewer  = cn.new('CompositorNodeViewer');      viewer.location = (780,-160)

cl.new(rl.outputs['Image'],        bloom.inputs['Image'])
cl.new(bloom.outputs['Image'],     add_g.inputs['Image'])
cl.new(bloom.outputs['Image'],     streak.inputs['Image'])
cl.new(streak.outputs['Image'],    add_g.inputs[2])
cl.new(add_g.outputs['Image'],     mix_v.inputs['Image'])
cl.new(ellipse.outputs['Mask'],    blur_v.inputs['Image'])
cl.new(blur_v.outputs['Image'],    inv_v.inputs['Color'])
cl.new(inv_v.outputs['Color'],     mix_v.inputs['Image_001'])
cl.new(mix_v.outputs['Image'],     lens.inputs['Image'])
cl.new(lens.outputs['Image'],      comp.inputs['Image'])
cl.new(lens.outputs['Image'],      viewer.inputs['Image'])

# ══════════════════════════════════════════════════════════════════════════════
# 9. RENDER OUTPUT
# ══════════════════════════════════════════════════════════════════════════════
out_dir = '/Users/deepakkumarrai/Documents/Blender-Antigravity/animation_frames/'
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath                    = out_dir + 'frame_'
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x               = 1080
scene.render.resolution_y               = 1080
scene.render.film_transparent           = False

# Save updated blend
bpy.ops.wm.save_as_mainfile(
    filepath='/Users/deepakkumarrai/Documents/Blender-Antigravity/TrigunAI_Animated.blend')

print("=== Full premium animation scene ready ===")
print(f"Engine : {scene.render.engine}")
print(f"Frames : {scene.frame_start}-{scene.frame_end} @ {scene.render.fps}fps")
print(f"Output : {scene.render.filepath}")
