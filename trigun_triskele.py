"""
TRIGUN TRISKELE — 3D Celtic triskele (3 spiral arms rolling into scrolls)
recreated from reference, with a cosmic NEBULA + stars texture (same look,
DIFFERENT colour), arms rotating (baked).

  blender45 -b --python trigun_triskele.py -- --mode still --color teal
  blender45 -b --python trigun_triskele.py -- --mode anim --frames 120 --color teal

--color: teal | violet | emerald | gold
"""
import bpy, bmesh, math, os, sys
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = 'still'; FRAMES = 120; COLOR = 'teal'
for i, a in enumerate(argv):
    if a == '--mode'  and i + 1 < len(argv): MODE  = argv[i + 1]
    if a == '--frames'and i + 1 < len(argv): FRAMES = int(argv[i + 1])
    if a == '--color' and i + 1 < len(argv): COLOR = argv[i + 1]

OUT = os.path.expanduser('~/trigun-triskele/')
os.makedirs(OUT, exist_ok=True); os.makedirs(OUT + 'frames/', exist_ok=True)

# palettes: (deep, mid, bright, star)
PAL = {
    'teal':    ((0.004, 0.022, 0.034), (0.04, 0.34, 0.40), (0.42, 0.82, 0.86), (0.85, 0.97, 1.0)),
    'violet':  ((0.020, 0.008, 0.045), (0.30, 0.10, 0.55), (0.80, 0.55, 1.00), (1.0, 0.9, 1.0)),
    'emerald': ((0.004, 0.030, 0.018), (0.06, 0.42, 0.22), (0.55, 0.98, 0.70), (0.9, 1.0, 0.85)),
    'gold':    ((0.040, 0.020, 0.004), (0.55, 0.34, 0.07), (1.00, 0.85, 0.45), (1.0, 0.95, 0.7)),
}
DEEP, MID, BRIGHT, STAR = PAL.get(COLOR, PAL['teal'])

# ── clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for d in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.lights):
    for it in list(d): d.remove(it)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'

# ── NEBULA material (same structure, recoloured) ──────────────────────────────
def nebula_mat(name, emit=1.9, deep=DEEP, mid=MID, bright=BRIGHT, star=STAR, stars=True,
               emission_only=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n, l = nt.nodes, nt.links; n.clear()
    out = n.new('ShaderNodeOutputMaterial')
    pr = n.new('ShaderNodeBsdfPrincipled')
    pr.inputs['Roughness'].default_value = 0.6
    pr.inputs['Metallic'].default_value = 0.0
    l.new(pr.outputs['BSDF'], out.inputs['Surface'])
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mp.inputs['Vector'])
    # DUST = soft large clouds + medium swirl, averaged (gaseous, not speckle)
    nz1 = n.new('ShaderNodeTexNoise'); nz1.inputs['Scale'].default_value = 2.7
    nz1.inputs['Detail'].default_value = 7.0; nz1.inputs['Roughness'].default_value = 0.6
    l.new(mp.outputs['Vector'], nz1.inputs['Vector'])
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 6.5
    nz2.inputs['Detail'].default_value = 5.0; nz2.inputs['Roughness'].default_value = 0.55
    l.new(mp.outputs['Vector'], nz2.inputs['Vector'])
    avg = n.new('ShaderNodeMix'); avg.data_type = 'FLOAT'; avg.inputs['Factor'].default_value = 0.5
    l.new(nz1.outputs['Fac'], avg.inputs[2]); l.new(nz2.outputs['Fac'], avg.inputs[3])
    # contrast curve so the gaps go dark and filaments glow (dusty, not opaque)
    ramp = n.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.10; cr.elements[0].color = (0, 0, 0, 1)        # gaps -> black
    cr.elements[1].position = 0.40; cr.elements[1].color = (*deep, 1)
    e_mid = cr.elements.new(0.66); e_mid.color = (*mid, 1)
    e2 = cr.elements.new(0.90); e2.color = (*bright, 1)
    l.new(avg.outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], pr.inputs['Base Color'])
    # emission = same nebula colour so it glows like dust
    em_mul = n.new('ShaderNodeVectorMath'); em_mul.operation = 'SCALE'
    em_mul.inputs['Scale'].default_value = emit
    l.new(ramp.outputs['Color'], em_mul.inputs[0])
    # star sparkles
    base_emit = ramp.outputs['Color']
    if stars:
        wn = n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'
        sm = n.new('ShaderNodeMapping'); sm.inputs['Scale'].default_value = (95, 95, 95)
        l.new(tc.outputs['Object'], sm.inputs['Vector']); l.new(sm.outputs['Vector'], wn.inputs['Vector'])
        thr = n.new('ShaderNodeMath'); thr.operation = 'GREATER_THAN'; thr.inputs[1].default_value = 0.976
        l.new(wn.outputs['Value'], thr.inputs[0])
        scn = n.new('ShaderNodeCombineColor'); scn.inputs['Red'].default_value = star[0]
        scn.inputs['Green'].default_value = star[1]; scn.inputs['Blue'].default_value = star[2]
        starcol = n.new('ShaderNodeVectorMath'); starcol.operation = 'SCALE'; starcol.inputs['Scale'].default_value = 5.0
        l.new(scn.outputs['Color'], starcol.inputs[0])
        thr_v = n.new('ShaderNodeCombineColor')
        l.new(thr.outputs['Value'], thr_v.inputs['Red']); l.new(thr.outputs['Value'], thr_v.inputs['Green']); l.new(thr.outputs['Value'], thr_v.inputs['Blue'])
        starmul = n.new('ShaderNodeVectorMath'); starmul.operation = 'MULTIPLY'
        l.new(starcol.outputs['Vector'], starmul.inputs[0])
        l.new(thr_v.outputs['Color'], starmul.inputs[1])
        addst = n.new('ShaderNodeVectorMath'); addst.operation = 'ADD'
        l.new(em_mul.outputs['Vector'], addst.inputs[0]); l.new(starmul.outputs['Vector'], addst.inputs[1])
        emit_out = addst.outputs['Vector']
    else:
        emit_out = em_mul.outputs['Vector']
    l.new(emit_out, pr.inputs['Emission Color'])
    pr.inputs['Emission Strength'].default_value = 1.0
    if emission_only:                      # pure emission surface (lights can't grey it)
        em = n.new('ShaderNodeEmission')
        l.new(emit_out, em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
        l.new(em.outputs['Emission'], out.inputs['Surface'])
    return m

mat = nebula_mat('Nebula', emit=1.5)
# NOTE: values are LINEAR; Standard view transform applies sRGB gamma which lifts
# darks a lot, so keep bg values tiny for a near-black field.
mat_bg = nebula_mat('NebulaBG', emit=1.0, emission_only=True,
                    deep=(0.0003, 0.0006, 0.0010), mid=(0.0020, 0.0070, 0.0095),
                    bright=(0.010, 0.032, 0.042), star=STAR, stars=True)

# ── triskele arm geometry (sweep + rolled scroll), as a tapering ribbon ────────
def arm_centerline():
    """clean comma: thin neck at centre -> body -> single-turn scroll. tangent-smooth."""
    pts, hw = [], []
    coil_c = Vector((0.30, 0.50))
    rho_max = 0.22; rho_end = 0.028; turns = 1.22
    psi0 = math.radians(-128)
    k = math.log(rho_end / rho_max)
    P0 = coil_c + rho_max * Vector((math.cos(psi0), math.sin(psi0)))   # coil outer start
    # coil tangent at s=0 (so the neck arrives tangent -> no S-bulge)
    dpsi = turns * 2 * math.pi; drho = rho_max * k
    T0 = (drho * Vector((math.cos(psi0), math.sin(psi0)))
          + rho_max * dpsi * Vector((-math.sin(psi0), math.cos(psi0)))).normalized()
    C = Vector((0.0, 0.0)); dist = (P0 - C).length; dir0 = (P0 - C).normalized()
    B1 = C + dir0 * dist * 0.45
    B2 = P0 - T0 * dist * 0.45
    # 1) neck: cubic bezier centre -> coil start (thin at centre, widening)
    nC = 24
    for i in range(nC):
        t = i / (nC - 1)
        b = ((1-t)**3 * C + 3*(1-t)**2*t * B1 + 3*(1-t)*t**2 * B2 + t**3 * P0)
        pts.append((b.x, b.y)); hw.append(0.050 + 0.055 * t)          # 0.05 centre -> 0.105 body
    # 2) scroll: ~1.2-turn log spiral; band THINNER than loop gap so the roll shows
    nK = 96
    for i in range(1, nK + 1):
        s = i / nK
        psi = psi0 + turns * 2 * math.pi * s
        rho = rho_max * math.exp(k * s)
        p = coil_c + rho * Vector((math.cos(psi), math.sin(psi)))
        pts.append((p.x, p.y)); hw.append(0.035 + 0.070 * math.exp(-2.6 * s))
    return pts, hw

def make_ribbon(name, pts, hw, mat, z=0.0):
    bm = bmesh.new()
    L, R = [], []
    n = len(pts)
    for i in range(n):
        x, y = pts[i]
        if i == 0: tx, ty = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1: tx, ty = x - pts[i-1][0], y - pts[i-1][1]
        else: tx, ty = pts[i+1][0] - pts[i-1][0], pts[i+1][1] - pts[i-1][1]
        tl = math.hypot(tx, ty) or 1.0
        px, py = -ty / tl, tx / tl
        w = hw[i]
        L.append(bm.verts.new((x + px * w, y + py * w, z)))
        R.append(bm.verts.new((x - px * w, y - py * w, z)))
    for i in range(n - 1):
        bm.faces.new([L[i], L[i+1], R[i+1], R[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + '_m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    s = o.modifiers.new('Sol', 'SOLIDIFY'); s.thickness = 0.07; s.offset = 0
    b = o.modifiers.new('Bev', 'BEVEL'); b.width = 0.02; b.segments = 3
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.shade_smooth(); o.select_set(False)
    return o

def rot(pts, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [(x * c - y * s, x * s + y * c) for (x, y) in pts]

base_pts, base_hw = arm_centerline()
arms = []
for k, deg in enumerate((90, 210, 330)):
    arms.append(make_ribbon(f'Arm{k}', rot(base_pts, deg - 90), base_hw, mat))

# centre hub — flat coplanar disc covering the junction
bpy.ops.mesh.primitive_cylinder_add(radius=0.155, depth=0.07, vertices=96, location=(0, 0, 0))
hub = bpy.context.active_object; hub.name = 'Hub'; hub.data.materials.append(mat)

# bake all modifiers, then BOOLEAN-UNION arms + hub into ONE smooth mesh
def apply_all(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        try: bpy.ops.object.modifier_apply(modifier=m.name)
        except Exception: pass
for a in arms: apply_all(a)
apply_all(hub)
bpy.context.view_layer.objects.active = hub
for a in arms:
    bm = hub.modifiers.new('u', 'BOOLEAN'); bm.operation = 'UNION'; bm.solver = 'EXACT'; bm.object = a
    try: bpy.ops.object.modifier_apply(modifier='u')
    except Exception: pass
for a in arms:
    bpy.data.objects.remove(a, do_unlink=True)
tris = hub; tris.name = 'Triskele'
# soften the unified silhouette + smooth shading
fb = tris.modifiers.new('FBev', 'BEVEL'); fb.width = 0.012; fb.segments = 2; fb.limit_method = 'ANGLE'
fb.angle_limit = math.radians(35)
bpy.context.view_layer.objects.active = tris; tris.select_set(True)
bpy.ops.object.shade_smooth(); tris.select_set(False)

# spinner empty
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
spin = bpy.context.active_object; spin.name = 'Spin'
tris.parent = spin

# ── background nebula plane ───────────────────────────────────────────────────
NO_BG = os.environ.get('NO_BG') == '1'
if not NO_BG:
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.6))
    bg = bpy.context.active_object; bg.name = 'BG'; bg.data.materials.append(mat_bg)

# ── lights (soft, since emissive) ─────────────────────────────────────────────
def light(t, loc, e, c, name, size=4):
    bpy.ops.object.light_add(type=t, location=loc); L = bpy.context.active_object
    L.name, L.data.energy, L.data.color = name, e, c
    if t == 'AREA': L.data.size = size
    return L
light('AREA', (3, 3, 5), 180, (1.0, 0.95, 0.9), 'Key')
light('AREA', (-3, -2, 4), 90, (0.6, 0.8, 1.0), 'Fill')

# ── camera (ortho, flat logo) ─────────────────────────────────────────────────
bpy.ops.object.camera_add(location=(0, 0, 8)); cam = bpy.context.active_object
cam.name = 'Cam'; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.5
cam.rotation_euler = Euler((0, 0, 0), 'XYZ'); scene.camera = cam

# ── world ─────────────────────────────────────────────────────────────────────
w = scene.world or bpy.data.worlds.new('W'); scene.world = w; w.use_nodes = True
w.node_tree.nodes.get('Background').inputs['Color'].default_value = (0.0, 0.0, 0.0, 1)
w.node_tree.nodes.get('Background').inputs['Strength'].default_value = 0.0

# ── Cycles GPU ────────────────────────────────────────────────────────────────
prefs = bpy.context.preferences.addons['cycles'].preferences
for dt in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = dt; prefs.get_devices()
        if any(d.type == dt for d in prefs.devices): break
    except Exception: pass
for d in prefs.devices: d.use = (d.type != 'CPU')
scene.cycles.device = 'GPU'; scene.cycles.use_denoising = True
try: scene.cycles.denoiser = 'OPTIX'
except Exception: pass
scene.cycles.max_bounces = 8
scene.view_settings.view_transform = 'Standard'

# subtle bloom
scene.use_nodes = True; tr = scene.node_tree; tr.nodes.clear()
rl = tr.nodes.new('CompositorNodeRLayers'); gl = tr.nodes.new('CompositorNodeGlare')
cp = tr.nodes.new('CompositorNodeComposite')
gl.glare_type, gl.threshold, gl.size, gl.quality, gl.mix = 'BLOOM', 0.8, 7, 'HIGH', 0.34
tr.links.new(rl.outputs['Image'], gl.inputs['Image']); tr.links.new(gl.outputs['Image'], cp.inputs['Image'])

scene.render.image_settings.file_format = 'PNG'

if MODE == 'still':
    scene.cycles.samples = 1024
    scene.render.resolution_x = scene.render.resolution_y = 1600
    scene.render.filepath = OUT + f'triskele_{COLOR}.png'
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'triskele.blend')
    print('[triskele] still ->', OUT)
else:
    scene.cycles.samples = 220
    scene.render.resolution_x = scene.render.resolution_y = 1080
    scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 30
    spin.rotation_euler = Euler((0, 0, 0), 'XYZ'); spin.keyframe_insert('rotation_euler', frame=1)
    spin.rotation_euler = Euler((0, 0, math.radians(360)), 'XYZ'); spin.keyframe_insert('rotation_euler', frame=FRAMES + 1)
    for fc in spin.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    scene.render.filepath = OUT + 'frames/f_'
    bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'triskele.blend')
    print('[triskele] anim ->', OUT + 'frames/')
