"""
TRIGUN INNOVATIONS — Complete Logo Build + All Deliverables
Run headless: blender --background --python trigun_logo_headless.py
"""
import bpy, bmesh, math, os
from mathutils import Vector, Euler

OUT = os.path.expanduser('~/Documents/Blender-Antigravity/trigun-logo-output/')
os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT + 'frames/', exist_ok=True)

# ── Clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in [bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.lights]:
    for item in list(d): d.remove(item)

scene = bpy.context.scene
scene.render.engine           = 'BLENDER_EEVEE_NEXT'
scene.frame_start, scene.frame_end = 1, 240
scene.render.fps              = 24

# ── Materials ─────────────────────────────────────────────────────────────────
# Vedic Guna colors — from Hindu tradition
# Sattva = White (purity, moonlight)   Rajas = Red (fire, passion)   Tamas = Dark (earth, night)
def make_mat(name, base, metallic=0.95, roughness=0.07,
             emit=None, emit_str=0.0, thin_film=300.0, coat=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    pbr = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(pbr.outputs['BSDF'], out.inputs['Surface'])
    pbr.inputs['Base Color'].default_value     = (*base, 1)
    pbr.inputs['Metallic'].default_value        = metallic
    pbr.inputs['Roughness'].default_value       = roughness
    pbr.inputs['Coat Weight'].default_value     = coat
    pbr.inputs['Coat Roughness'].default_value  = 0.04
    if 'Thin Film Thickness' in pbr.inputs:
        pbr.inputs['Thin Film Thickness'].default_value = thin_film
    if emit and emit_str > 0:
        pbr.inputs['Emission Color'].default_value    = (*emit, 1)
        pbr.inputs['Emission Strength'].default_value = emit_str
    return mat

C_SATTVA = (0.90, 0.92, 1.00)          # White — purity, moonlight
C_RAJAS  = (0.82, 0.04, 0.04)          # Red — fire, passion, action
C_TAMAS  = (0.04, 0.04, 0.18)          # Dark navy — earth, night, density
C_CENTER = (0.02, 0.02, 0.10)          # Deep navy center
C_TEXT   = (0.70, 0.78, 1.00)          # Cool white text

mat_s = make_mat('Sattva', C_SATTVA, emit=C_SATTVA, emit_str=3.5, thin_film=180)
mat_r = make_mat('Rajas',  C_RAJAS,  emit=C_RAJAS,  emit_str=4.0, thin_film=120)
mat_t = make_mat('Tamas',  C_TAMAS,  emit=(0.08,0.08,0.60), emit_str=3.2, thin_film=500)
mat_c = make_mat('Center', C_CENTER, emit=(0.12,0.12,0.75), emit_str=3.0)
mat_text = make_mat('Text', C_TEXT,  metallic=0.80, roughness=0.14,
                    emit=C_TEXT, emit_str=0.8, thin_film=150)
mat_sub  = make_mat('TextSub', (0.38,0.52,0.85), metallic=0.60, roughness=0.22,
                    emit=(0.38,0.52,0.85), emit_str=0.45)
mat_cap  = make_mat('Caption', (0.28,0.38,0.65), metallic=0.40, roughness=0.30,
                    emit=(0.28,0.38,0.65), emit_str=0.28)

# ── Triskelion arm ────────────────────────────────────────────────────────────
def make_arm(name, start_deg, mat, sweep=-138, n=48,
             inner_r=0.13, outer_r=1.08, max_w=0.21, depth=0.10):
    bm = bmesh.new()
    ov, iv = [], []
    for i in range(n + 1):
        t   = i / n
        ang = math.radians(start_deg + sweep * t)
        r   = inner_r + (outer_r - inner_r) * t
        w   = max_w * math.sin(t * math.pi) * (1.0 - 0.18 * t)
        cx, cy = r * math.cos(ang), r * math.sin(ang)
        perp   = ang + math.pi / 2
        px, py = math.cos(perp), math.sin(perp)
        ov.append(bm.verts.new((cx + w*px, cy + w*py, 0)))
        iv.append(bm.verts.new((cx - w*px, cy - w*py, 0)))
    bm.verts.ensure_lookup_table()
    for i in range(n):
        bm.faces.new([ov[i], ov[i+1], iv[i+1], iv[i]])
    # Crystal tip
    ta  = math.radians(start_deg + sweep)
    tr  = outer_r + 0.14
    tip = bm.verts.new((tr*math.cos(ta), tr*math.sin(ta), 0.07))
    bm.faces.new([ov[-1], tip, iv[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + '_m')
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    s = obj.modifiers.new('Sol', 'SOLIDIFY')
    s.thickness, s.offset = depth, 0.0
    b = obj.modifiers.new('Bev', 'BEVEL')
    b.width, b.segments, b.limit_method = 0.012, 3, 'ANGLE'
    b.angle_limit = math.radians(55)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)
    return obj

# Three arms — SATTVA top, RAJAS bottom-right, TAMAS bottom-left
arm_s = make_arm('Arm_Sattva', 90,  mat_s)
arm_r = make_arm('Arm_Rajas',  210, mat_r)
arm_t = make_arm('Arm_Tamas',  330, mat_t)

# ── Center orb ────────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0,0,0), segments=64, ring_count=32)
orb = bpy.context.active_object
orb.name = 'Center_Orb'
orb.data.materials.append(mat_c)
bpy.ops.object.shade_smooth()

# ── Tip orbs ──────────────────────────────────────────────────────────────────
def tip_pos(start, sweep, r=1.14):
    a = math.radians(start + sweep)
    return (r*math.cos(a), r*math.sin(a), 0)

def add_orb(name, pos, mat, radius=0.065):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=pos, segments=32, ring_count=16)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

orb_s = add_orb('Orb_Sattva', tip_pos(90,  -138), mat_s)
orb_r = add_orb('Orb_Rajas',  tip_pos(210, -138), mat_r)
orb_t = add_orb('Orb_Tamas',  tip_pos(330, -138), mat_t)

# ── Guna labels ───────────────────────────────────────────────────────────────
for lbl, start, mat in [('SATTVA',90,mat_s),('RAJAS',210,mat_r),('TAMAS',330,mat_t)]:
    pos = tip_pos(start, -138, r=1.40)
    bpy.ops.object.text_add(location=pos)
    t = bpy.context.active_object
    t.name = f'Label_{lbl}'
    t.data.body            = lbl
    t.data.align_x         = 'CENTER'
    t.data.align_y         = 'CENTER'
    t.data.size            = 0.085
    t.data.extrude         = 0.006
    t.data.space_character = 1.8
    t.data.materials.append(mat)

# ── Text hierarchy ────────────────────────────────────────────────────────────
# TRIGUN INNOVATIONS — company name
bpy.ops.object.text_add(location=(0, -1.60, 0))
tx1 = bpy.context.active_object
tx1.name = 'Text_Company'
tx1.data.body            = 'TRIGUN INNOVATIONS'
tx1.data.align_x         = 'CENTER'
tx1.data.size            = 0.30
tx1.data.extrude         = 0.026
tx1.data.space_character = 1.1
tx1.data.materials.append(mat_text)

# Trigun Studio — product name
bpy.ops.object.text_add(location=(0, -1.98, 0))
tx2 = bpy.context.active_object
tx2.name = 'Text_Product'
tx2.data.body            = 'Trigun Studio'
tx2.data.align_x         = 'CENTER'
tx2.data.size            = 0.165
tx2.data.extrude         = 0.013
tx2.data.space_character = 1.8
tx2.data.materials.append(mat_sub)

# — a product of TrigunAI — caption
bpy.ops.object.text_add(location=(0, -2.22, 0))
tx3 = bpy.context.active_object
tx3.name = 'Text_Caption'
tx3.data.body            = '— a product of TrigunAI —'
tx3.data.align_x         = 'CENTER'
tx3.data.size            = 0.080
tx3.data.extrude         = 0.005
tx3.data.space_character = 1.4
tx3.data.materials.append(mat_cap)

# ── Lighting ──────────────────────────────────────────────────────────────────
def add_light(ltype, loc, energy, color, name, size=None, spot_size=None):
    bpy.ops.object.light_add(type=ltype, location=loc)
    l = bpy.context.active_object
    l.name, l.data.energy, l.data.color = name, energy, color
    if size: l.data.size = size
    if spot_size: l.data.spot_size = math.radians(spot_size)
    return l

add_light('AREA',  ( 3.5,  2.5,  6.0), 900, (0.90,0.95,1.00), 'Key',   size=4)
add_light('AREA',  (-4.5, -1.5,  3.0), 300, (0.15,0.35,1.00), 'Fill',  size=6)
add_light('SPOT',  ( 0.0, -5.0, -1.5), 600, (1.00,0.80,0.25), 'Rim',   spot_size=55)
add_light('AREA',  ( 0.0,  0.0, -3.0), 200, (0.30,0.10,0.60), 'Under', size=3)

# Per-guna colored glow at each tip
sp = tip_pos(90,  -138, r=0.9)
rp = tip_pos(210, -138, r=0.9)
tp = tip_pos(330, -138, r=0.9)
add_light('POINT', (*sp[:2], 0.3), 280, C_SATTVA,         'Glow_Sattva')
add_light('POINT', (*rp[:2], 0.3), 350, C_RAJAS,           'Glow_Rajas')
add_light('POINT', (*tp[:2], 0.3), 300, (0.08,0.08,0.80),  'Glow_Tamas')

# ── Camera ────────────────────────────────────────────────────────────────────
bpy.ops.object.camera_add(location=(0, 0, 9.5))
cam = bpy.context.active_object
cam.name               = 'Logo_Cam'
cam.data.type          = 'ORTHO'
cam.data.ortho_scale   = 5.4
cam.rotation_euler     = Euler((0, 0, 0), 'XYZ')
scene.camera = cam

# ── World ─────────────────────────────────────────────────────────────────────
world = scene.world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value    = (0.005, 0.002, 0.015, 1)
bg.inputs['Strength'].default_value = 1.0

# ── Spin animation ────────────────────────────────────────────────────────────
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0))
spin = bpy.context.active_object
spin.name = 'Spin_Group'
for obj in [arm_s, arm_r, arm_t, orb, orb_s, orb_r, orb_t]:
    obj.parent = spin

spin.rotation_euler = Euler((0,0,0), 'XYZ')
spin.keyframe_insert('rotation_euler', frame=1)
spin.rotation_euler = Euler((0,0,math.radians(360)), 'XYZ')
spin.keyframe_insert('rotation_euler', frame=241)
for fc in spin.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

# ── Compositor: Bloom + Streaks ───────────────────────────────────────────────
scene.use_nodes = True
tree = scene.node_tree
tree.nodes.clear()
rl     = tree.nodes.new('CompositorNodeRLayers')
bloom  = tree.nodes.new('CompositorNodeGlare')
streak = tree.nodes.new('CompositorNodeGlare')
comp   = tree.nodes.new('CompositorNodeComposite')
view   = tree.nodes.new('CompositorNodeViewer')

bloom.glare_type, bloom.threshold, bloom.size, bloom.quality, bloom.mix = 'BLOOM', 0.65, 9, 'HIGH', 0.80
streak.glare_type, streak.threshold, streak.streaks, streak.mix, streak.fade = 'STREAKS', 0.90, 4, 0.45, 0.92
streak.angle_offset = math.radians(22.5)

rl.location=(-500,0); bloom.location=(-200,0); streak.location=(100,0)
comp.location=(450,100); view.location=(450,-100)
links = tree.links
links.new(rl.outputs['Image'],     bloom.inputs['Image'])
links.new(bloom.outputs['Image'],  streak.inputs['Image'])
links.new(streak.outputs['Image'], comp.inputs['Image'])
links.new(streak.outputs['Image'], view.inputs['Image'])

print("Scene built. Starting renders...")

# ════════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 1 — Still, dark background, 2048px (for website hero, social)
# ════════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent = False
scene.render.resolution_x = 2048
scene.render.resolution_y = 2048
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode  = 'RGB'
scene.render.image_settings.compression = 15
scene.frame_set(1)
scene.render.filepath = OUT + 'trigun_2k_dark.png'
bpy.ops.render.render(write_still=True)
print("✓ DONE: trigun_2k_dark.png (2048×2048 dark bg)")

# ════════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 2 — Still, transparent background, 2048px (for print, Figma, overlay)
# ════════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = OUT + 'trigun_2k_transparent.png'
bpy.ops.render.render(write_still=True)
print("✓ DONE: trigun_2k_transparent.png (2048×2048 transparent)")

# ════════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 3 — Icon, dark bg, 512px (favicon, app icon, profile pic)
# ════════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent = False
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.image_settings.color_mode = 'RGB'
# Zoom into just the symbol — tighter ortho scale
cam.data.ortho_scale = 3.2
scene.render.filepath = OUT + 'trigun_512_icon.png'
bpy.ops.render.render(write_still=True)
print("✓ DONE: trigun_512_icon.png (512×512 icon)")

# Restore full scale
cam.data.ortho_scale = 5.4

# ════════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 4 — Animation frames (1080×1080, 240 frames = 10 sec loop)
# ════════════════════════════════════════════════════════════════════════════════
scene.render.film_transparent = False
scene.render.resolution_x = 1080
scene.render.resolution_y = 1080
scene.render.image_settings.color_mode  = 'RGB'
scene.render.image_settings.compression = 15
scene.render.filepath = OUT + 'frames/frame_'

bpy.ops.render.render(animation=True)
print("✓ DONE: frames/ (240 PNG frames)")

# ════════════════════════════════════════════════════════════════════════════════
# DELIVERABLE 5 — Save .blend file
# ════════════════════════════════════════════════════════════════════════════════
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'trigun_logo.blend')
print("✓ DONE: trigun_logo.blend")

print("\n══════════════════════════════════════")
print("ALL RENDERS COMPLETE")
print("Output:", OUT)
print("══════════════════════════════════════")
