"""
TRIGUN MEDALLION — recreate of the reference emblem
  copper Celtic-rope ring + 4 teal diamond gems + dark glowing core + electric-blue
  INFINITY (lemniscate) rope, plus one extra half-infinity loop "wing" at top.
  Inner infinity assembly ROTATES (baked). Whole medallion pops up from screen.

Modes:
  blender45 -b --python trigun_medallion.py -- --mode still
  blender45 -b --python trigun_medallion.py -- --mode anim --frames 120
"""
import bpy, bmesh, math, os, sys
from mathutils import Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = 'still'; FRAMES = 120
for i, a in enumerate(argv):
    if a == '--mode' and i + 1 < len(argv): MODE = argv[i + 1]
    if a == '--frames' and i + 1 < len(argv): FRAMES = int(argv[i + 1])

OUT = os.path.expanduser('~/trigun-medallion/')
os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT + 'frames/', exist_ok=True)

# ── clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for d in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.lights):
    for it in list(d): d.remove(it)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'

# ── materials ─────────────────────────────────────────────────────────────────
def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    return m, nt, p

# Copper with knotwork bump
mat_cu, nt, p = new_mat('Copper')
p.inputs['Base Color'].default_value = (0.71, 0.37, 0.16, 1)
p.inputs['Metallic'].default_value = 1.0
p.inputs['Roughness'].default_value = 0.30
if 'Anisotropic' in p.inputs: p.inputs['Anisotropic'].default_value = 0.5
if 'Coat Weight' in p.inputs:
    p.inputs['Coat Weight'].default_value = 0.4; p.inputs['Coat Roughness'].default_value = 0.1
tc = nt.nodes.new('ShaderNodeTexCoord')
wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.inputs['Scale'].default_value = 5.0
wv.inputs['Distortion'].default_value = 8.0; wv.inputs['Detail'].default_value = 3.0
nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 12.0
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25
nt.links.new(wv.outputs['Color'], bmp.inputs['Height'])
nt.links.new(bmp.outputs['Normal'], p.inputs['Normal'])
rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.22; rr.inputs['To Max'].default_value = 0.42
nt.links.new(nz.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])

# Brighter copper rims
mat_rim, _, pr = new_mat('CopperRim')
pr.inputs['Base Color'].default_value = (0.86, 0.52, 0.26, 1)
pr.inputs['Metallic'].default_value = 1.0; pr.inputs['Roughness'].default_value = 0.16

# Teal inner glow border (matches reference inner ring)
mat_teal, _, pt = new_mat('TealRing')
pt.inputs['Base Color'].default_value = (0.0, 0.5, 0.5, 1)
pt.inputs['Metallic'].default_value = 0.4; pt.inputs['Roughness'].default_value = 0.2
pt.inputs['Emission Color'].default_value = (0.0, 0.85, 0.85, 1)
pt.inputs['Emission Strength'].default_value = 2.6

# Teal gem
mat_gem, ntg, pg = new_mat('Gem')
pg.inputs['Base Color'].default_value = (0.02, 0.55, 0.55, 1)
pg.inputs['Metallic'].default_value = 0.0; pg.inputs['Roughness'].default_value = 0.04
if 'Transmission Weight' in pg.inputs: pg.inputs['Transmission Weight'].default_value = 0.6
pg.inputs['IOR'].default_value = 2.3
pg.inputs['Emission Color'].default_value = (0.0, 0.85, 0.9, 1)
pg.inputs['Emission Strength'].default_value = 2.2

# Electric-blue energy (infinity + wing) — keyframable emission strength
def energy_mat(name):
    m, n2, pe = new_mat(name)
    pe.inputs['Base Color'].default_value = (0.02, 0.10, 0.28, 1)
    pe.inputs['Metallic'].default_value = 0.85; pe.inputs['Roughness'].default_value = 0.12
    if 'Thin Film Thickness' in pe.inputs: pe.inputs['Thin Film Thickness'].default_value = 420.0
    if 'Thin Film IOR' in pe.inputs: pe.inputs['Thin Film IOR'].default_value = 1.5
    pe.inputs['Emission Color'].default_value = (0.20, 0.75, 1.0, 1)
    pe.inputs['Emission Strength'].default_value = 7.0
    return m, pe.inputs['Emission Strength']
mat_energy, energy_str = energy_mat('Energy')

# Lightning
mat_bolt, _, pb = new_mat('Bolt')
pb.inputs['Base Color'].default_value = (0.4, 0.85, 1.0, 1)
pb.inputs['Emission Color'].default_value = (0.55, 0.9, 1.0, 1)
pb.inputs['Emission Strength'].default_value = 16.0
bolt_str = pb.inputs['Emission Strength']

# Glow disc (radial)
mat_glow, ntd, pgw = new_mat('Glow')
gt = ntd.nodes.new('ShaderNodeTexGradient'); gt.gradient_type = 'SPHERICAL'
gtc = ntd.nodes.new('ShaderNodeTexCoord')
ntd.links.new(gtc.outputs['Object'], gt.inputs['Vector'])
ramp = ntd.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.50; ramp.color_ramp.elements[0].color = (0.0, 0.018, 0.06, 1)
ramp.color_ramp.elements[1].position = 1.0;  ramp.color_ramp.elements[1].color = (0.0, 0.40, 0.92, 1)
ntd.links.new(gt.outputs['Color'], ramp.inputs['Fac'])
# emission shader for the disc
emi = ntd.nodes.new('ShaderNodeEmission')
ntd.links.new(ramp.outputs['Color'], emi.inputs['Color'])
emi.inputs['Strength'].default_value = 1.1
out_d = mat_glow.node_tree.nodes['Material Output']
ntd.links.new(emi.outputs['Emission'], out_d.inputs['Surface'])

# ── helpers ───────────────────────────────────────────────────────────────────
def make_tube(name, pts, bevel, mat, cyclic=True, caps=True, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts): sp.points[i].co = (x, y, z, 1)
    sp.use_cyclic_u = cyclic
    cu.bevel_depth = bevel; cu.bevel_resolution = res; cu.use_fill_caps = caps
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def make_torus(name, R, r, mat, z=0.0, major=128, minor=24):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r,
        major_segments=major, minor_segments=minor, location=(0, 0, z))
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(mat); bpy.ops.object.shade_smooth()
    return o

# ── COPPER RING ───────────────────────────────────────────────────────────────
R_RING = 1.18
ring_base = make_torus('RingBase', R_RING, 0.120, mat_cu, major=160, minor=28)
# braided rope = two toroidal coils (double helix)
def coil_pts(R, a, winds, n=900, phase=0.0):
    out = []
    for i in range(n + 1):
        u = 2 * math.pi * i / n
        rr = R + a * math.cos(winds * u + phase)
        z = a * math.sin(winds * u + phase)
        out.append((rr * math.cos(u), rr * math.sin(u), z))
    return out
coilA = make_tube('CoilA', coil_pts(R_RING, 0.125, 28, phase=0.0), 0.064, mat_cu)
coilB = make_tube('CoilB', coil_pts(R_RING, 0.125, 28, phase=math.pi), 0.064, mat_cu)
# rims: copper outer, teal inner glow border
rim_in = make_torus('RimIn', R_RING - 0.235, 0.022, mat_teal, major=160, minor=16)
rim_out = make_torus('RimOut', R_RING + 0.225, 0.026, mat_rim, major=160, minor=16)

# ── TEAL DIAMOND GEMS at N/E/S/W ──────────────────────────────────────────────
def octa(name, sx, sz, mat, loc, ang, zrot_extra=0.0):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in
         [(sx, 0, 0), (-sx, 0, 0), (0, sx, 0), (0, -sx, 0), (0, 0, sz), (0, 0, -sz)]]
    for a, b, c in [(0,2,4),(2,1,4),(1,3,4),(3,0,4),
                    (0,2,5),(2,1,5),(1,3,5),(3,0,5)]:
        try: bm.faces.new([v[a], v[b], v[c]])
        except Exception: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + '_m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat); o.location = loc
    o.rotation_euler = Euler((0, 0, ang + zrot_extra), 'XYZ')
    return o

def make_gem(name, angle, R):
    cx, cy = R * math.cos(angle), R * math.sin(angle)
    bezel = octa(name + '_bezel', 0.26, 0.05, mat_rim, (cx, cy, 0.17), angle)   # copper diamond setting
    gem = octa(name + '_gem', 0.165, 0.13, mat_gem, (cx, cy, 0.23), angle)      # teal jewel
    return [bezel, gem]
gem_objs = []
for k, deg in enumerate((90, 0, 270, 180)):
    gem_objs += make_gem(f'Gem{k}', math.radians(deg), R_RING)
gems = gem_objs

# ── DARK GLOW CORE DISC ───────────────────────────────────────────────────────
bpy.ops.mesh.primitive_circle_add(radius=R_RING - 0.18, fill_type='NGON', location=(0, 0, -0.10))
disc = bpy.context.active_object; disc.name = 'CoreDisc'; disc.data.materials.append(mat_glow)

# ── INNER INFINITY (rotates) ──────────────────────────────────────────────────
def lemniscate(a, n=240, sy=1.0, z=0.0):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        d = 1 + math.sin(t) ** 2
        pts.append((a * math.cos(t) / d, a * sy * math.sin(t) * math.cos(t) / d, z))
    return pts
def lemniscate_lobe(a, n=120, sy=1.0):  # one loop (right lobe) of the infinity
    pts = []
    for i in range(n + 1):
        t = -math.pi / 2 + math.pi * i / n   # right lobe through origin
        d = 1 + math.sin(t) ** 2
        pts.append((a * math.cos(t) / d, a * sy * math.sin(t) * math.cos(t) / d, 0))
    return pts

A_INF = 0.64
infinity = make_tube('Infinity', lemniscate(A_INF, sy=0.80), 0.055, mat_energy)
# extra half-infinity "wing" loop — one more lobe rising from the centre (top)
wing = make_tube('WingLoop', lemniscate_lobe(0.46, sy=0.95), 0.050, mat_energy, cyclic=False)
wing.rotation_euler = Euler((0, 0, math.radians(90)), 'XYZ')  # lobe points UP from centre

# central vertical lightning bolt (stylized zigzag) + 2 arcs
def zig(p0, p1, segs=10, jit=0.06):
    out = []
    for i in range(segs + 1):
        t = i / segs
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        if 0 < i < segs:
            x += jit * math.sin(i * 2.3) * (1 if i % 2 else -1)
            y += jit * 0.5 * math.cos(i * 1.7)
        out.append((x, y, 0.05))
    return out
# subtle vertical lightning behind the infinity, centred
bolt = make_tube('Bolt', [(x, y, -0.06) for (x, y, _) in zig((0, 0.52), (0, -0.52), 12, 0.045)], 0.010, mat_bolt, cyclic=False, caps=False)
arc1 = make_tube('Arc1', [(x, y, -0.05) for (x, y, _) in zig((-0.34, 0.12), (0.32, -0.08), 8, 0.035)], 0.007, mat_bolt, cyclic=False, caps=False)
arc2 = make_tube('Arc2', [(x, y, -0.05) for (x, y, _) in zig((0.30, 0.16), (-0.30, -0.14), 8, 0.035)], 0.007, mat_bolt, cyclic=False, caps=False)

# spinner empty holds rotating inner energy
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
spinner = bpy.context.active_object; spinner.name = 'Spinner'
for o in (infinity, wing, bolt, arc1, arc2): o.parent = spinner

# ── ROOT empty (everything) for pop-up ────────────────────────────────────────
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
root = bpy.context.active_object; root.name = 'Root'
for o in (ring_base, coilA, coilB, rim_in, rim_out, disc, spinner, *gems):
    if o.parent is None: o.parent = root

# ── lights ────────────────────────────────────────────────────────────────────
def light(t, loc, e, c, name, size=None, spot=None):
    bpy.ops.object.light_add(type=t, location=loc); L = bpy.context.active_object
    L.name, L.data.energy, L.data.color = name, e, c
    if size: L.data.size = size
    if spot: L.data.spot_size = math.radians(spot)
    return L
light('AREA', (3.5, 3.0, 5.0), 1150, (1.0, 0.85, 0.65), 'Key', size=5)
light('AREA', (-4.0, -2.0, 3.5), 500, (0.4, 0.6, 1.0), 'Fill', size=7)
light('AREA', (0, -4.5, 2.0), 700, (1.0, 0.7, 0.4), 'RimWarm', size=4)
light('POINT', (0, 0, 1.2), 200, (0.2, 0.7, 1.0), 'CoreGlow')

# ── camera (perspective for pop-out depth) ────────────────────────────────────
bpy.ops.object.camera_add(location=(0, 0, 6.4)); cam = bpy.context.active_object
cam.name = 'Cam'; cam.data.lens = 70; cam.rotation_euler = Euler((0, 0, 0), 'XYZ')
scene.camera = cam

# ── world ─────────────────────────────────────────────────────────────────────
w = scene.world or bpy.data.worlds.new('W'); scene.world = w; w.use_nodes = True
wbg = w.node_tree.nodes.get('Background')
wbg.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1); wbg.inputs['Strength'].default_value = 1.0

# ── Cycles GPU ────────────────────────────────────────────────────────────────
prefs = bpy.context.preferences.addons['cycles'].preferences
for dt in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = dt; prefs.get_devices()
        if any(d.type == dt for d in prefs.devices): break
    except Exception: pass
for d in prefs.devices: d.use = (d.type != 'CPU')
scene.cycles.device = 'GPU'
scene.cycles.use_denoising = True
try: scene.cycles.denoiser = 'OPTIX'
except Exception: pass
scene.cycles.max_bounces = 12
try: scene.view_settings.view_transform = 'Khronos PBR Neutral'
except Exception: scene.view_settings.view_transform = 'Standard'

# ── compositor: strong bloom for the energy ───────────────────────────────────
scene.use_nodes = True; tr = scene.node_tree; tr.nodes.clear()
rl = tr.nodes.new('CompositorNodeRLayers'); gl = tr.nodes.new('CompositorNodeGlare')
cp = tr.nodes.new('CompositorNodeComposite')
gl.glare_type, gl.threshold, gl.size, gl.quality, gl.mix = 'BLOOM', 0.82, 7, 'HIGH', 0.32
tr.links.new(rl.outputs['Image'], gl.inputs['Image'])
tr.links.new(gl.outputs['Image'], cp.inputs['Image'])

scene.render.image_settings.file_format = 'PNG'

# ── STILL ─────────────────────────────────────────────────────────────────────
if MODE == 'still':
    scene.cycles.samples = 1024
    scene.render.resolution_x = scene.render.resolution_y = 1600
    scene.render.filepath = OUT + 'medallion_still.png'
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'medallion.blend')
    print('[medallion] still ->', OUT)

# ── ANIM (pop-up + baked rotation) ────────────────────────────────────────────
else:
    scene.cycles.samples = 256
    scene.render.resolution_x = scene.render.resolution_y = 1080
    scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 30

    # spinner: full 360 over the clip (seamless loop)
    spinner.rotation_euler = Euler((0, 0, 0), 'XYZ'); spinner.keyframe_insert('rotation_euler', frame=1)
    spinner.rotation_euler = Euler((0, 0, math.radians(360)), 'XYZ'); spinner.keyframe_insert('rotation_euler', frame=FRAMES + 1)
    for fc in spinner.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

    # pop-up: root scale 0 -> overshoot -> settle, move toward camera
    POP = 26
    for f, s, z in [(1, 0.02, -2.2), (POP, 1.08, 0.15), (POP + 8, 0.98, 0.0), (POP + 14, 1.0, 0.0)]:
        root.scale = (s, s, s); root.location = (0, 0, z)
        root.keyframe_insert('scale', frame=f); root.keyframe_insert('location', frame=f)

    # energy ignites during/after the pop
    for f, v in [(1, 0.0), (POP, 4.0), (POP + 12, 7.0)]:
        energy_str.default_value = v; energy_str.keyframe_insert('default_value', frame=f)
    for f, v in [(1, 0.0), (POP, 8.0), (POP + 6, 20.0), (POP + 12, 16.0)]:
        bolt_str.default_value = v; bolt_str.keyframe_insert('default_value', frame=f)

    scene.render.filepath = OUT + 'frames/f_'
    bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT + 'medallion.blend')
    print('[medallion] anim frames ->', OUT + 'frames/')
