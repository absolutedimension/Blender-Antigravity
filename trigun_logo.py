"""
TRIGUN STUDIO — Brand Logo
Three Guna triskelion: Sattva (Blue) · Rajas (Gold) · Tamas (Violet)
"""

import bpy, bmesh, math
from mathutils import Vector, Euler

# ── Clear scene ───────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in [bpy.data.materials, bpy.data.meshes, bpy.data.curves]:
    for item in d:
        d.remove(item)

# ── Scene / render ────────────────────────────────────────────────────────────
scene = bpy.context.scene
scene.render.engine            = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x      = 2048
scene.render.resolution_y      = 2048
scene.render.film_transparent  = True
scene.frame_start, scene.frame_end = 1, 240
scene.render.fps               = 24

# ── Material factory ──────────────────────────────────────────────────────────
def make_mat(name, base, metallic=0.95, roughness=0.07,
             emit=None, emit_str=0.0, thin_film=350.0, coat=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    pbr = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(pbr.outputs['BSDF'], out.inputs['Surface'])
    pbr.inputs['Base Color'].default_value      = (*base, 1)
    pbr.inputs['Metallic'].default_value         = metallic
    pbr.inputs['Roughness'].default_value        = roughness
    pbr.inputs['Coat Weight'].default_value      = coat
    pbr.inputs['Coat Roughness'].default_value   = 0.04
    if 'Thin Film Thickness' in pbr.inputs:
        pbr.inputs['Thin Film Thickness'].default_value = thin_film
    if emit and emit_str > 0:
        pbr.inputs['Emission Color'].default_value    = (*emit, 1)
        pbr.inputs['Emission Strength'].default_value = emit_str
    return mat

# Brand colors (linear)
C_SATTVA = (0.018, 0.212, 0.813)   # #0a74e8 blue
C_RAJAS  = (0.673, 0.360, 0.005)   # #d19a0a gold
C_TAMAS  = (0.241, 0.048, 0.866)   # #7c3aed violet
C_NAVY   = (0.004, 0.016, 0.150)   # #031268 navy
C_WHITE  = (0.600, 0.720, 0.950)   # cool white text

mat_sattva = make_mat('Sattva', C_SATTVA, emit=C_SATTVA, emit_str=2.0, thin_film=320)
mat_rajas  = make_mat('Rajas',  C_RAJAS,  emit=C_RAJAS,  emit_str=1.6, thin_film=260)
mat_tamas  = make_mat('Tamas',  C_TAMAS,  emit=C_TAMAS,  emit_str=2.4, thin_film=440)
mat_navy   = make_mat('Navy',   C_NAVY,   emit=C_NAVY,   emit_str=0.8, thin_film=200)
mat_text   = make_mat('Text',   C_WHITE,  metallic=0.80, roughness=0.14,
                      emit=C_WHITE, emit_str=0.7, thin_film=150)
mat_sub    = make_mat('TextSub',(0.35,0.55,0.88), metallic=0.65, roughness=0.22,
                      emit=(0.35,0.55,0.88), emit_str=0.4)

# ── Triskelion arm builder ────────────────────────────────────────────────────
def make_arm(name, start_deg, mat, depth=0.10, inner_r=0.13, outer_r=1.08,
             max_w=0.21, sweep=138, n=48):
    """
    Curved blade arm: sweeps outward from center, tapered at both ends.
    The arm curves anti-clockwise (positive sweep from start_deg).
    """
    bm = bmesh.new()
    ov, iv = [], []

    for i in range(n + 1):
        t   = i / n
        ang = math.radians(start_deg + sweep * t)
        r   = inner_r + (outer_r - inner_r) * t
        # Width profile: 0 at root, peak ~55%, taper to 0 at tip
        w   = max_w * math.sin(t * math.pi) * (1.0 - 0.18 * t)

        cx, cy   = r * math.cos(ang), r * math.sin(ang)
        perp     = ang + math.pi / 2
        px, py   = math.cos(perp), math.sin(perp)

        ov.append(bm.verts.new((cx + w * px, cy + w * py, 0)))
        iv.append(bm.verts.new((cx - w * px, cy - w * py, 0)))

    bm.verts.ensure_lookup_table()
    for i in range(n):
        bm.faces.new([ov[i], ov[i+1], iv[i+1], iv[i]])

    # Crystal tip: raised point at arm terminus
    tip_ang   = math.radians(start_deg + sweep)
    tip_r     = outer_r + 0.14
    tip_v     = bm.verts.new((tip_r * math.cos(tip_ang),
                               tip_r * math.sin(tip_ang), 0.07))
    bm.faces.new([ov[-1], tip_v, iv[-1]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name + '_m')
    bm.to_mesh(mesh); bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)

    # Solidify
    s = obj.modifiers.new('Sol', 'SOLIDIFY')
    s.thickness, s.offset = depth, 0.0

    # Bevel for crisp-but-soft edges
    b = obj.modifiers.new('Bev', 'BEVEL')
    b.width, b.segments = 0.012, 3
    b.limit_method = 'ANGLE'
    b.angle_limit   = math.radians(55)

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)

    return obj

# ── Three arms ─────────────────────────────────────────────────────────────────
# Sattva: starts pointing UP (90°), sweeps clockwise
arm_s = make_arm('Arm_Sattva', start_deg=90,  mat=mat_sattva, sweep=-138)
# Rajas:  starts at 210° (bottom-right), sweeps clockwise
arm_r = make_arm('Arm_Rajas',  start_deg=210, mat=mat_rajas,  sweep=-138)
# Tamas:  starts at 330° (bottom-left), sweeps clockwise
arm_t = make_arm('Arm_Tamas',  start_deg=330, mat=mat_tamas,  sweep=-138)

# ── Central orb: where the three Gunas converge ───────────────────────────────
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0,0,0),
                                      segments=64, ring_count=32)
orb = bpy.context.active_object
orb.name = 'Center_Orb'
orb.data.materials.append(mat_navy)
bpy.ops.object.shade_smooth()

# Three tiny Guna orbs at arm tips
def tip_pos(start_deg, sweep, r=1.14):
    a = math.radians(start_deg + sweep)
    return (r * math.cos(a), r * math.sin(a), 0)

def add_orb(name, pos, mat, radius=0.065):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=pos,
                                          segments=32, ring_count=16)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

orb_s = add_orb('Orb_Sattva', tip_pos(90,  -138), mat_sattva)
orb_r = add_orb('Orb_Rajas',  tip_pos(210, -138), mat_rajas)
orb_t = add_orb('Orb_Tamas',  tip_pos(330, -138), mat_tamas)

# ── Text: TRIGUN ──────────────────────────────────────────────────────────────
bpy.ops.object.text_add(location=(0, -1.60, 0))
txt_main = bpy.context.active_object
txt_main.name = 'Text_Trigun'
txt_main.data.body            = 'TRIGUN'
txt_main.data.align_x         = 'CENTER'
txt_main.data.size            = 0.40
txt_main.data.extrude         = 0.028
txt_main.data.space_character = 1.25
txt_main.data.materials.append(mat_text)

# ── Text: STUDIO ─────────────────────────────────────────────────────────────
bpy.ops.object.text_add(location=(0, -2.02, 0))
txt_sub = bpy.context.active_object
txt_sub.name = 'Text_Studio'
txt_sub.data.body            = 'STUDIO'
txt_sub.data.align_x         = 'CENTER'
txt_sub.data.size            = 0.175
txt_sub.data.extrude         = 0.014
txt_sub.data.space_character = 3.0   # wide letter-spacing
txt_sub.data.materials.append(mat_sub)

# ── Guna labels near tips ─────────────────────────────────────────────────────
label_data = [
    ('SATTVA', tip_pos(90,  -138, r=1.38), mat_sattva),
    ('RAJAS',  tip_pos(210, -138, r=1.38), mat_rajas),
    ('TAMAS',  tip_pos(330, -138, r=1.38), mat_tamas),
]
for lbl, pos, mat in label_data:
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

# ── Lighting ──────────────────────────────────────────────────────────────────
def add_light(ltype, loc, energy, color, name, size=None, spot_size=None):
    bpy.ops.object.light_add(type=ltype, location=loc)
    l = bpy.context.active_object
    l.name = name
    l.data.energy = energy
    l.data.color  = color
    if size:       l.data.size       = size
    if spot_size:  l.data.spot_size  = math.radians(spot_size)
    return l

add_light('AREA',  (3.5,  2.5,  6.0), 900,  (0.90, 0.95, 1.00), 'Key',  size=4)
add_light('AREA',  (-4.5,-1.5,  3.0), 300,  (0.15, 0.35, 1.00), 'Fill', size=6)
add_light('SPOT',  (0,   -5.0, -1.5), 600,  (1.00, 0.80, 0.25), 'Rim',  spot_size=55)
add_light('AREA',  (0,    0,   -3.0), 200,  (0.30, 0.10, 0.60), 'Under',size=3)

# Per-guna colored points at tips to make each arm glow its own color
sp = tip_pos(90,  -138, r=0.9)
rp = tip_pos(210, -138, r=0.9)
tp = tip_pos(330, -138, r=0.9)
add_light('POINT', (*sp[:2], 0.3), 200, C_SATTVA, 'Glow_Sattva')
add_light('POINT', (*rp[:2], 0.3), 200, C_RAJAS,  'Glow_Rajas')
add_light('POINT', (*tp[:2], 0.3), 200, C_TAMAS,  'Glow_Tamas')

# ── Camera ────────────────────────────────────────────────────────────────────
bpy.ops.object.camera_add(location=(0, 0, 9.5))
cam = bpy.context.active_object
cam.name          = 'Logo_Cam'
cam.data.type     = 'ORTHO'
cam.data.ortho_scale = 5.4
cam.rotation_euler   = Euler((0, 0, 0), 'XYZ')
scene.camera = cam

# ── World background ──────────────────────────────────────────────────────────
world = scene.world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value    = (0.005, 0.009, 0.082, 1)
bg.inputs['Strength'].default_value = 0.04

# ── Animation: triskelion spins, text and labels stay still ──────────────────
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
spin_group = bpy.context.active_object
spin_group.name = 'Spin_Group'

for obj in [arm_s, arm_r, arm_t, orb, orb_s, orb_r, orb_t]:
    obj.parent = spin_group

# Full 360° rotation over 240 frames (10 sec at 24fps)
spin_group.rotation_euler = Euler((0, 0, 0), 'XYZ')
spin_group.keyframe_insert('rotation_euler', frame=1)
spin_group.rotation_euler = Euler((0, 0, math.radians(360)), 'XYZ')
spin_group.keyframe_insert('rotation_euler', frame=241)

# Constant linear spin
action = spin_group.animation_data.action
for fc in action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

# ── Compositor: Bloom + light streaks ────────────────────────────────────────
scene.use_nodes = True
tree  = scene.node_tree
tree.nodes.clear()

rl     = tree.nodes.new('CompositorNodeRLayers')
bloom  = tree.nodes.new('CompositorNodeGlare')
streak = tree.nodes.new('CompositorNodeGlare')
comp   = tree.nodes.new('CompositorNodeComposite')
view   = tree.nodes.new('CompositorNodeViewer')

bloom.glare_type  = 'BLOOM'
bloom.threshold   = 0.80
bloom.size        = 9
bloom.quality     = 'HIGH'
bloom.mix         = 0.65

streak.glare_type = 'STREAKS'
streak.threshold  = 1.40
streak.streaks    = 4
streak.angle_offset = math.radians(22.5)
streak.mix        = 0.35
streak.fade       = 0.92

rl.location     = (-500, 0)
bloom.location  = (-200, 0)
streak.location = ( 100, 0)
comp.location   = ( 450, 100)
view.location   = ( 450,-100)

links = tree.links
links.new(rl.outputs['Image'],     bloom.inputs['Image'])
links.new(bloom.outputs['Image'],  streak.inputs['Image'])
links.new(streak.outputs['Image'], comp.inputs['Image'])
links.new(streak.outputs['Image'], view.inputs['Image'])

# ── Output path ──────────────────────────────────────────────────────────────
import os
out_dir = os.path.expanduser('~/Documents/Blender-Antigravity/trigun-logo-output/')
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath = out_dir + 'trigun_logo_'

print("=" * 60)
print("  TRIGUN STUDIO LOGO — Scene ready")
print("  Arms:   SATTVA (90°→-48°)  RAJAS (210°→72°)  TAMAS (330°→192°)")
print(f"  Output: {out_dir}")
print("  Render: F12 for still  |  Ctrl+F12 for animation")
print("=" * 60)
