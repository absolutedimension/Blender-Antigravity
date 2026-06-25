"""
TRIGUN INNOVATIONS — Animation only (optimised for headless Cycles/Metal)
"""
import bpy, bmesh, math, os
from mathutils import Vector, Euler

OUT = os.path.expanduser('~/Documents/Blender-Antigravity/trigun-logo-output/')
FRAMES_DIR = OUT + 'frames/'
os.makedirs(FRAMES_DIR, exist_ok=True)

# ── Clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in [bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.lights]:
    for item in list(d): d.remove(item)

scene = bpy.context.scene

# ── Use Cycles with Metal GPU (Apple Silicon) ─────────────────────────────────
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'
prefs.get_devices()
for d in prefs.devices:
    d.use = True
    print(f"  Device: {d.name} use={d.use}")

scene.cycles.device         = 'GPU'
scene.cycles.samples        = 24    # fast — logo is emissive, doesn't need many
scene.cycles.use_denoising = True

scene.frame_start = 1
scene.frame_end   = 120            # 5-second loop at 24fps
scene.render.fps  = 24

# ── Materials ─────────────────────────────────────────────────────────────────
def make_mat(name, base, metallic=0.95, roughness=0.07,
             emit=None, emit_str=0.0, coat=0.6):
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

C_S = (0.90, 0.92, 1.00)   # Sattva — White
C_R = (0.82, 0.04, 0.04)   # Rajas  — Red
C_T = (0.04, 0.04, 0.18)   # Tamas  — Dark navy
C_C = (0.02, 0.02, 0.10)   # Center
C_W = (0.70, 0.78, 1.00)   # Text

mat_s    = make_mat('Sattva', C_S, emit=C_S, emit_str=4.0)
mat_r    = make_mat('Rajas',  C_R, emit=C_R, emit_str=5.0)
mat_t    = make_mat('Tamas',  C_T, emit=(0.08,0.08,0.70), emit_str=4.0)
mat_c    = make_mat('Center', C_C, emit=(0.12,0.12,0.80), emit_str=4.0)
mat_text = make_mat('Text',   C_W, metallic=0.80, roughness=0.14, emit=C_W, emit_str=1.2)
mat_sub  = make_mat('Sub', (0.38,0.52,0.85), metallic=0.60, roughness=0.22,
                    emit=(0.38,0.52,0.85), emit_str=0.6)
mat_cap  = make_mat('Cap', (0.28,0.38,0.65), metallic=0.40, roughness=0.30,
                    emit=(0.28,0.38,0.65), emit_str=0.35)

# ── Arm builder ───────────────────────────────────────────────────────────────
def make_arm(name, start_deg, mat, sweep=-138, n=48,
             inner_r=0.13, outer_r=1.08, max_w=0.21, depth=0.10):
    bm = bmesh.new()
    ov, iv = [], []
    for i in range(n + 1):
        t   = i / n
        ang = math.radians(start_deg + sweep * t)
        r   = inner_r + (outer_r - inner_r) * t
        w   = max_w * math.sin(t * math.pi) * (1.0 - 0.18 * t)
        cx, cy = r*math.cos(ang), r*math.sin(ang)
        perp = ang + math.pi/2
        ov.append(bm.verts.new((cx + w*math.cos(perp), cy + w*math.sin(perp), 0)))
        iv.append(bm.verts.new((cx - w*math.cos(perp), cy - w*math.sin(perp), 0)))
    bm.verts.ensure_lookup_table()
    for i in range(n):
        bm.faces.new([ov[i], ov[i+1], iv[i+1], iv[i]])
    ta  = math.radians(start_deg + sweep)
    tr  = outer_r + 0.14
    tip = bm.verts.new((tr*math.cos(ta), tr*math.sin(ta), 0.07))
    bm.faces.new([ov[-1], tip, iv[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name+'_m')
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    s = obj.modifiers.new('Sol','SOLIDIFY'); s.thickness=depth; s.offset=0
    b = obj.modifiers.new('Bev','BEVEL'); b.width=0.012; b.segments=3
    b.limit_method='ANGLE'; b.angle_limit=math.radians(55)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True); bpy.ops.object.shade_smooth(); obj.select_set(False)
    return obj

arm_s = make_arm('Arm_Sattva', 90,  mat_s)
arm_r = make_arm('Arm_Rajas',  210, mat_r)
arm_t = make_arm('Arm_Tamas',  330, mat_t)

# ── Center + tip orbs ─────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0,0,0), segments=32, ring_count=16)
orb = bpy.context.active_object; orb.name='Center'; orb.data.materials.append(mat_c)
bpy.ops.object.shade_smooth()

def tip_pos(s, sw, r=1.14):
    a = math.radians(s+sw); return (r*math.cos(a), r*math.sin(a), 0)

def add_orb(name, pos, mat, radius=0.065):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=pos, segments=24, ring_count=12)
    o = bpy.context.active_object; o.name=name; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o

os_obj = add_orb('Orb_S', tip_pos(90,  -138), mat_s)
or_obj = add_orb('Orb_R', tip_pos(210, -138), mat_r)
ot_obj = add_orb('Orb_T', tip_pos(330, -138), mat_t)

# ── Guna labels ───────────────────────────────────────────────────────────────
for lbl, st, mat in [('SATTVA',90,mat_s),('RAJAS',210,mat_r),('TAMAS',330,mat_t)]:
    pos = tip_pos(st, -138, r=1.42)
    bpy.ops.object.text_add(location=pos)
    t = bpy.context.active_object; t.name=f'L_{lbl}'
    t.data.body=lbl; t.data.align_x='CENTER'; t.data.align_y='CENTER'
    t.data.size=0.085; t.data.extrude=0.006; t.data.space_character=1.8
    t.data.materials.append(mat)

# ── Text ──────────────────────────────────────────────────────────────────────
for body, loc, size, ext, spc, mat in [
    ('TRIGUN INNOVATIONS', (0,-1.60,0), 0.30, 0.026, 1.1, mat_text),
    ('Trigun Studio',      (0,-1.98,0), 0.165,0.013, 1.8, mat_sub),
    ('— a product of TrigunAI —', (0,-2.22,0), 0.080, 0.005, 1.4, mat_cap),
]:
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.active_object
    t.data.body=body; t.data.align_x='CENTER'; t.data.size=size
    t.data.extrude=ext; t.data.space_character=spc
    t.data.materials.append(mat)

# ── Lights ────────────────────────────────────────────────────────────────────
def add_light(lt, loc, e, col, name, sz=None, ss=None):
    bpy.ops.object.light_add(type=lt, location=loc)
    l=bpy.context.active_object; l.name=name; l.data.energy=e; l.data.color=col
    if sz: l.data.size=sz
    if ss: l.data.spot_size=math.radians(ss)
    return l

add_light('AREA',  ( 3.5, 2.5,  6.0), 900, (0.90,0.95,1.00), 'Key',  sz=4)
add_light('AREA',  (-4.5,-1.5,  3.0), 300, (0.15,0.35,1.00), 'Fill', sz=6)
add_light('SPOT',  ( 0.0,-5.0, -1.5), 600, (1.00,0.80,0.25), 'Rim',  ss=55)
add_light('AREA',  ( 0.0, 0.0, -3.0), 200, (0.30,0.10,0.60), 'Under',sz=3)

sp=tip_pos(90,-138,0.9); rp=tip_pos(210,-138,0.9); tp=tip_pos(330,-138,0.9)
add_light('POINT',(*sp[:2],0.3), 280, C_S,           'GS')
add_light('POINT',(*rp[:2],0.3), 350, C_R,           'GR')
add_light('POINT',(*tp[:2],0.3), 300, (0.08,0.08,0.80),'GT')

# ── Camera ────────────────────────────────────────────────────────────────────
bpy.ops.object.camera_add(location=(0,0,9.5))
cam=bpy.context.active_object; cam.name='Cam'
cam.data.type='ORTHO'; cam.data.ortho_scale=5.4
cam.rotation_euler=Euler((0,0,0),'XYZ')
scene.camera=cam

# ── World ─────────────────────────────────────────────────────────────────────
world=scene.world; world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(0.005,0.002,0.015,1)
bg.inputs['Strength'].default_value=0.5
scene.render.film_transparent=False

# ── Compositor ────────────────────────────────────────────────────────────────
scene.use_nodes=True; tree=scene.node_tree; tree.nodes.clear()
rl=tree.nodes.new('CompositorNodeRLayers')
bloom=tree.nodes.new('CompositorNodeGlare')
comp=tree.nodes.new('CompositorNodeComposite')
bloom.glare_type='BLOOM'; bloom.threshold=0.60; bloom.size=8; bloom.mix=0.75
tree.links.new(rl.outputs['Image'], bloom.inputs['Image'])
tree.links.new(bloom.outputs['Image'], comp.inputs['Image'])

# ── Spin animation (120 frames = 5 sec loop) ──────────────────────────────────
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0))
spin=bpy.context.active_object; spin.name='Spin'
for obj in [arm_s, arm_r, arm_t, orb, os_obj, or_obj, ot_obj]:
    obj.parent=spin

spin.rotation_euler=Euler((0,0,0),'XYZ')
spin.keyframe_insert('rotation_euler', frame=1)
spin.rotation_euler=Euler((0,0,math.radians(360)),'XYZ')
spin.keyframe_insert('rotation_euler', frame=121)
for fc in spin.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation='LINEAR'

# ── RENDER ANIMATION ─────────────────────────────────────────────────────────
scene.render.resolution_x=1080
scene.render.resolution_y=1080
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.filepath = FRAMES_DIR + 'frame_'

print("Rendering 120 frames at 1080x1080 with Metal GPU + 24 samples...")
bpy.ops.render.render(animation=True)
print(f"✓ Frames saved to {FRAMES_DIR}")
