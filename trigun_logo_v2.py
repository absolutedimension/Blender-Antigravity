"""
TRIGUN — Logo V2 (refined deep-tech mark)
Built on the original triskelion (three comma-wings) but:
  - NO text, NO guna labels  -> pure symbol, drops into any size/place
  - brand GOLD->AMBER gradient replaces the primary red
  - premium iridescent-metal material (thin-film + anisotropic + micro-noise texture)
  - tighter / more compact framing
  - Cycles GPU, path-traced, OptiX denoise -> high quality

Run on EC2 (A10G):
  blender45 --background --python trigun_logo_v2.py -- --palette molten_gold
  blender45 --background --python trigun_logo_v2.py -- --palette gold_triad
"""
import bpy, bmesh, math, os, sys

# ── args ──────────────────────────────────────────────────────────────────────
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PALETTE = 'molten_gold'
for i, a in enumerate(argv):
    if a == '--palette' and i + 1 < len(argv):
        PALETTE = argv[i + 1]

OUT = os.path.expanduser('~/trigun-logo-v2/')
os.makedirs(OUT, exist_ok=True)

# ── color ramp helpers ────────────────────────────────────────────────────────
def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def ramp(stops, t):
    """stops = [(pos, (r,g,b)), ...] sorted by pos in [0,1]."""
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        if p0 <= t <= p1:
            lt = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
            return lerp(c0, c1, lt)
    return stops[-1][1]

# inner(root) -> mid -> tip
GOLD = [(0.0, (0.34, 0.12, 0.012)),   # deep bronze root
        (0.45, (0.92, 0.55, 0.10)),    # rich amber-gold
        (0.78, (1.00, 0.80, 0.30)),    # bright gold
        (1.0, (1.00, 0.96, 0.78))]     # white-gold tip
# FIRE — molten gold with an orange/ember flame flavour (the mark denotes fire)
FIRE = [(0.0,  (0.30, 0.035, 0.006)),  # dark ember root
        (0.30, (0.78, 0.16, 0.02)),     # deep flame orange-red
        (0.55, (1.00, 0.42, 0.05)),     # hot orange
        (0.78, (1.00, 0.70, 0.16)),     # orange-gold
        (1.0,  (1.00, 0.95, 0.66))]     # white-hot gold tip
PLAT = [(0.0, (0.20, 0.22, 0.28)),
        (0.5, (0.62, 0.66, 0.74)),
        (1.0, (0.98, 0.99, 1.00))]
VIOLET = [(0.0, (0.14, 0.04, 0.26)),
          (0.5, (0.42, 0.18, 0.78)),
          (1.0, (0.80, 0.62, 1.00))]

if PALETTE == 'molten_gold':
    ARM_RAMPS = [FIRE, FIRE, FIRE]       # molten gold + fire/ember flavour
    BG = (0.012, 0.005, 0.002)
elif PALETTE == 'gold_triad':
    ARM_RAMPS = [GOLD, PLAT, VIOLET]     # gold hero + platinum + violet
    BG = (0.008, 0.007, 0.012)
else:
    ARM_RAMPS = [GOLD, GOLD, GOLD]
    BG = (0.010, 0.007, 0.004)

# ── clear ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.lights):
    for it in list(d):
        d.remove(it)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'

# ── premium iridescent-metal material driven by per-vertex gradient ───────────
def make_metal(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new('ShaderNodeOutputMaterial')
    pbr = n.new('ShaderNodeBsdfPrincipled')
    l.new(pbr.outputs['BSDF'], out.inputs['Surface'])

    # vertex-color gradient -> base + emission color
    attr = n.new('ShaderNodeAttribute'); attr.attribute_name = 'grad'
    # slight saturation/contrast lift for richer metal
    huesat = n.new('ShaderNodeHueSaturation')
    huesat.inputs['Saturation'].default_value = 1.12
    huesat.inputs['Value'].default_value = 1.05
    l.new(attr.outputs['Color'], huesat.inputs['Color'])
    l.new(huesat.outputs['Color'], pbr.inputs['Base Color'])

    pbr.inputs['Metallic'].default_value = 1.0
    pbr.inputs['Roughness'].default_value = 0.18
    if 'Anisotropic' in pbr.inputs:
        pbr.inputs['Anisotropic'].default_value = 0.55
    if 'Coat Weight' in pbr.inputs:
        pbr.inputs['Coat Weight'].default_value = 0.6
        pbr.inputs['Coat Roughness'].default_value = 0.05
    # thin-film iridescence — oil-slick shimmer, thickness VARIES over the surface
    # so the rainbow sheen shifts across each wing (more iridescent shimmer)
    if 'Thin Film IOR' in pbr.inputs:
        pbr.inputs['Thin Film IOR'].default_value = 1.52
    if 'Thin Film Thickness' in pbr.inputs:
        tc2 = n.new('ShaderNodeTexCoord')
        wav = n.new('ShaderNodeTexWave')        # banded shimmer along the form
        wav.wave_type = 'BANDS'; wav.bands_direction = 'DIAGONAL'
        wav.inputs['Scale'].default_value = 2.2
        wav.inputs['Distortion'].default_value = 6.0
        wav.inputs['Detail'].default_value = 2.0
        l.new(tc2.outputs['Object'], wav.inputs['Vector'])
        nz2 = n.new('ShaderNodeTexNoise')        # break up the bands organically
        nz2.inputs['Scale'].default_value = 3.5
        l.new(tc2.outputs['Object'], nz2.inputs['Vector'])
        mixf = n.new('ShaderNodeMix'); mixf.data_type = 'FLOAT'
        mixf.inputs['Factor'].default_value = 0.5
        l.new(wav.outputs['Color'], mixf.inputs[2])
        l.new(nz2.outputs['Fac'], mixf.inputs[3])
        tmap = n.new('ShaderNodeMapRange')
        tmap.inputs['To Min'].default_value = 180.0   # thin -> warm golds
        tmap.inputs['To Max'].default_value = 720.0   # thick -> magenta/teal shimmer
        l.new(mixf.outputs[0], tmap.inputs['Value'])
        l.new(tmap.outputs['Result'], pbr.inputs['Thin Film Thickness'])

    # emission only near the very tip (t>0.72) and gentle -> metal reads, tips spark
    emit_ramp = n.new('ShaderNodeMapRange')
    emit_ramp.inputs['From Min'].default_value = 0.72
    emit_ramp.inputs['From Max'].default_value = 1.0
    emit_ramp.inputs['To Min'].default_value = 0.0
    emit_ramp.inputs['To Max'].default_value = 1.1
    emit_ramp.clamp = True
    l.new(attr.outputs['Alpha'], emit_ramp.inputs['Value'])
    l.new(huesat.outputs['Color'], pbr.inputs['Emission Color'])
    l.new(emit_ramp.outputs['Result'], pbr.inputs['Emission Strength'])

    # micro brushed/noise texture on roughness + faint bump
    tc = n.new('ShaderNodeTexCoord')
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 220.0
    noise.inputs['Detail'].default_value = 4.0
    l.new(tc.outputs['Object'], noise.inputs['Vector'])
    rmap = n.new('ShaderNodeMapRange')
    rmap.inputs['To Min'].default_value = 0.13
    rmap.inputs['To Max'].default_value = 0.24
    l.new(noise.outputs['Fac'], rmap.inputs['Value'])
    l.new(rmap.outputs['Result'], pbr.inputs['Roughness'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.06
    l.new(noise.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], pbr.inputs['Normal'])
    return mat

# ── triskelion arm (comma / wing), gradient baked into vertex colors ──────────
def make_arm(name, start_deg, color_ramp, mat, sweep=-150, n=64,
             inner_r=0.20, outer_r=1.02, max_w=0.215, depth=0.11):
    bm = bmesh.new()
    ov, iv, tvals = [], [], []
    for i in range(n + 1):
        t = i / n
        ang = math.radians(start_deg + sweep * t)
        r = inner_r + (outer_r - inner_r) * (t ** 0.92)      # eased radius
        w = max_w * math.sin(t * math.pi) ** 0.85 * (1.0 - 0.12 * t)
        cx, cy = r * math.cos(ang), r * math.sin(ang)
        perp = ang + math.pi / 2
        px, py = math.cos(perp), math.sin(perp)
        z = 0.05 * math.sin(t * math.pi)                     # gentle lift mid-arm
        ov.append(bm.verts.new((cx + w * px, cy + w * py, z))); tvals.append(t)
        iv.append(bm.verts.new((cx - w * px, cy - w * py, z))); tvals.append(t)
    bm.verts.ensure_lookup_table()
    for i in range(n):
        bm.faces.new([ov[i], ov[i + 1], iv[i + 1], iv[i]])
    # crystal tip
    ta = math.radians(start_deg + sweep)
    tr = outer_r + 0.10
    tip = bm.verts.new((tr * math.cos(ta), tr * math.sin(ta), 0.10)); tvals.append(1.0)
    bm.faces.new([ov[-1], tip, iv[-1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new(name + '_m')
    bm.to_mesh(mesh); bm.free()

    # bake gradient into a FLOAT_COLOR point attribute 'grad' (rgb=color, a=t)
    ca = mesh.color_attributes.new(name='grad', type='FLOAT_COLOR', domain='POINT')
    for vidx, t in enumerate(tvals):
        c = color_ramp(t)
        ca.data[vidx].color = (c[0], c[1], c[2], t)

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    s = obj.modifiers.new('Sol', 'SOLIDIFY'); s.thickness, s.offset = depth, 0.0
    b = obj.modifiers.new('Bev', 'BEVEL')
    b.width, b.segments, b.limit_method = 0.018, 4, 'ANGLE'
    b.angle_limit = math.radians(50)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)
    return obj

def ramp_fn(stops):
    return lambda t: ramp(stops, t)

arms = []
mat_pool = [make_metal(f'Metal_{i}') for i in range(3)]
for i, start in enumerate((90, 210, 330)):
    arms.append(make_arm(f'Arm_{i}', start, ramp_fn(ARM_RAMPS[i]), mat_pool[i]))

# ── center node — small bright hub (the eye of the spiral) ────────────────────
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.115, location=(0, 0, 0.03),
                                     segments=64, ring_count=32)
orb = bpy.context.active_object; orb.name = 'Center'
hub = bpy.data.materials.new('Hub'); hub.use_nodes = True
hn = hub.node_tree.nodes; hl = hub.node_tree.links
hn.clear()
ho = hn.new('ShaderNodeOutputMaterial'); hp = hn.new('ShaderNodeBsdfPrincipled')
hl.new(hp.outputs['BSDF'], ho.inputs['Surface'])
hub_col = (1.0, 0.86, 0.45) if PALETTE == 'molten_gold' else (0.95, 0.95, 1.0)
hp.inputs['Base Color'].default_value = (*hub_col, 1)
hp.inputs['Metallic'].default_value = 1.0
hp.inputs['Roughness'].default_value = 0.12
hp.inputs['Emission Color'].default_value = (*hub_col, 1)
hp.inputs['Emission Strength'].default_value = 1.8
orb.data.materials.append(hub)
bpy.ops.object.shade_smooth()

# ── lighting — studio 3-point + per-arm warm kicks ────────────────────────────
def add_light(ltype, loc, energy, color, name, size=None, spot=None):
    bpy.ops.object.light_add(type=ltype, location=loc)
    L = bpy.context.active_object
    L.name, L.data.energy, L.data.color = name, energy, color
    if size: L.data.size = size
    if spot: L.data.spot_size = math.radians(spot)
    return L

add_light('AREA', (3.6, 2.6, 6.0), 2200, (1.00, 0.97, 0.90), 'Key', size=4)
add_light('AREA', (-4.6, -1.4, 3.2), 700, (0.60, 0.66, 1.00), 'Fill', size=7)
add_light('SPOT', (0.0, -5.2, -1.2), 1400, (1.00, 0.74, 0.30), 'Rim', spot=60)
add_light('AREA', (0.0, 0.0, -3.0), 400, (0.85, 0.45, 0.10), 'Under', size=3)
# subtle warm kicks (low) just to glint the iridescence, not to glow
for start, en, col in ((90, 90, (1.0, 0.80, 0.35)),
                       (210, 90, (1.0, 0.62, 0.20)),
                       (330, 90, (1.0, 0.88, 0.55))):
    a = math.radians(start - 150)
    add_light('POINT', (0.85 * math.cos(a), 0.85 * math.sin(a), 0.5), en, col, f'Kick_{start}')

# ── camera — tight, compact framing of the mark ───────────────────────────────
from mathutils import Euler
bpy.ops.object.camera_add(location=(0, 0, 9.5))
cam = bpy.context.active_object; cam.name = 'Cam'
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.95
cam.rotation_euler = Euler((0, 0, 0), 'XYZ')
scene.camera = cam

# ── world ─────────────────────────────────────────────────────────────────────
world = scene.world or bpy.data.worlds.new('W'); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (*BG, 1)
bg.inputs['Strength'].default_value = 1.0

# ── Cycles GPU + quality ──────────────────────────────────────────────────────
prefs = bpy.context.preferences.addons['cycles'].preferences
chosen = None
for dt in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = dt
        prefs.get_devices()
        if any(d.type == dt for d in prefs.devices):
            chosen = dt; break
    except Exception:
        continue
for d in prefs.devices:
    d.use = (d.type != 'CPU')
scene.cycles.device = 'GPU'
scene.cycles.samples = 1024
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPTIX'
except Exception:
    pass
scene.cycles.max_bounces = 16
# color-true transform so the gold stays gold (AgX desaturates highlights to white)
try:
    scene.view_settings.view_transform = 'Khronos PBR Neutral'
except Exception:
    try:
        scene.view_settings.view_transform = 'Standard'
    except Exception as e:
        print('[trigun v2] view transform fallback:', e)
scene.view_settings.look = 'None'
print(f"[trigun v2] palette={PALETTE} device={chosen or 'CPU'}")

# ── compositor — bloom + subtle streaks ───────────────────────────────────────
scene.use_nodes = True
tree = scene.node_tree; tree.nodes.clear()
rl = tree.nodes.new('CompositorNodeRLayers')
bloom = tree.nodes.new('CompositorNodeGlare')
comp = tree.nodes.new('CompositorNodeComposite')
# subtle halo only on the brightest tips/hub — no star flares (dated)
bloom.glare_type, bloom.threshold, bloom.size, bloom.quality, bloom.mix = 'BLOOM', 1.0, 7, 'HIGH', 0.18
tl = tree.links
tl.new(rl.outputs['Image'], bloom.inputs['Image'])
tl.new(bloom.outputs['Image'], comp.inputs['Image'])

# ── render deliverables ───────────────────────────────────────────────────────
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.compression = 15

def render(path, res, transparent, ortho):
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.film_transparent = transparent
    scene.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    cam.data.ortho_scale = ortho
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('  wrote', path)

P = PALETTE
render(f'{OUT}{P}_dark_2k.png', 2048, False, 2.95)
render(f'{OUT}{P}_transparent_2k.png', 2048, True, 2.95)
render(f'{OUT}{P}_icon_1k.png', 1024, False, 2.55)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}{P}.blend')
print(f"[trigun v2] DONE palette={P} -> {OUT}")
