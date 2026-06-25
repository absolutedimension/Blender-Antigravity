"""
VR Immersive Scene — "Path of Light"  v5  (PREMIUM POLISH)
Quest-3 optimized · Pinterest-inspired bioluminescent forest
"""
import bpy, bmesh, math, random, os, sys, time
from mathutils import Vector, Euler, Matrix
random.seed(11)
_T0 = time.time()
def log(m):
    print(f"[{time.time()-_T0:6.2f}s] {m}", flush=True)

OUT     = os.path.expanduser('~/Documents/Blender-Antigravity/')
BLEND   = OUT + 'vr_scene.blend'
PREVIEW = OUT + 'vr_scene_preview.png'

# ── Reset ─────────────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for d in [bpy.data.materials, bpy.data.meshes, bpy.data.curves,
          bpy.data.lights, bpy.data.cameras, bpy.data.particles, bpy.data.worlds,
          bpy.data.textures]:
    for it in list(d):
        try: d.remove(it)
        except: pass
master = bpy.context.scene.collection
for c in list(bpy.data.collections):
    try: bpy.data.collections.remove(c)
    except: pass

scene = bpy.context.scene

# ── Render & VR scale ─────────────────────────────────────────────────────────
scene.unit_settings.system        = 'METRIC'
scene.unit_settings.length_unit   = 'METERS'
scene.render.engine               = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x         = 1920
scene.render.resolution_y         = 1080
scene.render.fps                  = 72

ee = scene.eevee
if hasattr(ee, 'use_volumetric_lights'):    ee.use_volumetric_lights = True
if hasattr(ee, 'volumetric_tile_size'):     ee.volumetric_tile_size  = '8'
if hasattr(ee, 'volumetric_samples'):       ee.volumetric_samples = 64
if hasattr(ee, 'use_bokeh_jittered'):       ee.use_bokeh_jittered = True

# Filmic + premium contrast for night scene
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look           = 'Medium High Contrast'
scene.view_settings.exposure       = 0.5
scene.view_settings.gamma          = 1.0

# ── Collections ───────────────────────────────────────────────────────────────
def col(n):
    c = bpy.data.collections.new(n); master.children.link(c); return c

C_WORLD, C_TERR, C_PATH, C_TREE, C_FLORA, C_FIRE, C_MTN, C_FX, C_CRYSTAL = (
    col('00_World'), col('10_Terrain'), col('20_Path'), col('30_Tree'),
    col('40_Flora'), col('50_Fireflies'), col('60_Mountains'), col('70_FX'),
    col('80_Crystals'))

def link_to(obj, c):
    for cc in list(obj.users_collection): cc.objects.unlink(obj)
    c.objects.link(obj)

# ── Material factory ──────────────────────────────────────────────────────────
def make_mat(name, base=(0.3,0.3,0.35), metallic=0.0, roughness=0.6,
             emit=None, emit_str=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    pbr = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(pbr.outputs['BSDF'], out.inputs['Surface'])
    pbr.inputs['Base Color'].default_value  = (*base, 1)
    pbr.inputs['Metallic'].default_value     = metallic
    pbr.inputs['Roughness'].default_value    = roughness
    pbr.inputs['Alpha'].default_value        = alpha
    if 'Transmission Weight' in pbr.inputs:
        pbr.inputs['Transmission Weight'].default_value = transmission
    if emit and emit_str > 0:
        pbr.inputs['Emission Color'].default_value    = (*emit, 1)
        pbr.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1.0: m.blend_method = 'BLEND'
    return m

def smooth_obj(o):
    for p in o.data.polygons: p.use_smooth = True
    o.data.update()

# ── Shared mesh template helpers ──────────────────────────────────────────────
def make_icosphere_mesh(radius=1.0, subdivisions=1, name='IcoTpl'):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

def make_cone_mesh(r1, r2, depth, vertices=6, name='ConeTpl'):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=vertices, radius1=r1, radius2=r2, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

def make_cylinder_mesh(radius, depth, vertices=8, name='CylTpl'):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=vertices, radius1=radius, radius2=radius, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

# Palette
C_GROUND     = (0.008, 0.014, 0.030)
C_PATH_CORE  = (0.95,  0.78,  0.25)
C_PATH_RIM   = (0.20,  0.85,  0.95)
C_TREE_BARK  = (0.020, 0.013, 0.008)
C_TREE_LEAF  = (0.10,  0.60,  0.95)
C_TREE_BLOSSOM=(0.95,  0.45,  0.85)
C_WATER      = (0.005, 0.025, 0.055)
C_MOON       = (0.95,  0.92,  0.78)
C_FIRE_GOLD  = (1.00,  0.78,  0.30)
C_FIRE_CYAN  = (0.40,  0.95,  1.00)
C_FLOWER_W   = (0.88,  0.92,  1.00)
C_MTN_DARK   = (0.005, 0.012, 0.030)
C_MTN_PEAK   = (0.10,  0.30,  0.55)
C_CRYSTAL_C  = (0.45,  0.92,  0.95)
C_CRYSTAL_M  = (0.85,  0.45,  0.95)
C_LILY       = (0.04,  0.30,  0.18)
C_LILY_GLOW  = (0.40,  0.95,  0.55)
C_GRASS_GLOW = (0.65,  0.95,  0.55)

mat_ground  = make_mat('M_Ground',     base=C_GROUND, roughness=0.85)
mat_path    = make_mat('M_PathGlow',   base=C_PATH_CORE, roughness=0.30,
                       emit=C_PATH_CORE, emit_str=4.0)
mat_pebble  = make_mat('M_Pebble',     base=C_PATH_CORE, metallic=0.1, roughness=0.20,
                       emit=C_PATH_CORE, emit_str=4.0)
mat_pebble_c= make_mat('M_PebbleCyan', base=C_PATH_RIM,  metallic=0.1, roughness=0.20,
                       emit=C_PATH_RIM,  emit_str=3.5)
mat_bark    = make_mat('M_Bark',       base=C_TREE_BARK, roughness=0.85)
mat_leaf    = make_mat('M_Leaf',       base=C_TREE_LEAF, roughness=0.20,
                       emit=C_TREE_LEAF, emit_str=2.5)
mat_blossom = make_mat('M_Blossom',    base=C_TREE_BLOSSOM, roughness=0.25,
                       emit=C_TREE_BLOSSOM, emit_str=2.0)
mat_strand  = make_mat('M_Strand',     base=C_TREE_LEAF, roughness=0.30,
                       emit=C_TREE_LEAF, emit_str=2.0)
mat_water   = make_mat('M_Water',      base=C_WATER, metallic=0.95, roughness=0.04,
                       emit=(0.02,0.10,0.18), emit_str=0.3)
mat_moon    = make_mat('M_Moon',       base=C_MOON, roughness=0.6,
                       emit=C_MOON, emit_str=6.0)
mat_fire_g  = make_mat('M_FireflyGold',base=C_FIRE_GOLD, roughness=0.4,
                       emit=C_FIRE_GOLD, emit_str=8.0)
mat_fire_c  = make_mat('M_FireflyCyan',base=C_FIRE_CYAN, roughness=0.4,
                       emit=C_FIRE_CYAN, emit_str=7.0)
mat_flower  = make_mat('M_Flower',     base=C_FLOWER_W, roughness=0.4,
                       emit=C_FLOWER_W, emit_str=2.0)
mat_mtn     = make_mat('M_Mountain',   base=C_MTN_DARK, roughness=0.95)
mat_mtn_pk  = make_mat('M_MountainPk', base=C_MTN_PEAK, roughness=0.45,
                       emit=C_MTN_PEAK, emit_str=1.2)
mat_crys_c  = make_mat('M_CrystalCyan',base=C_CRYSTAL_C, roughness=0.05,
                       emit=C_CRYSTAL_C, emit_str=5.0, alpha=0.85, transmission=0.6)
mat_crys_m  = make_mat('M_CrystalMag', base=C_CRYSTAL_M, roughness=0.05,
                       emit=C_CRYSTAL_M, emit_str=4.0, alpha=0.85, transmission=0.6)
mat_lily    = make_mat('M_Lily',       base=C_LILY, roughness=0.5,
                       emit=C_LILY_GLOW, emit_str=2.0)
mat_lily_c  = make_mat('M_LilyCenter', base=C_LILY_GLOW, roughness=0.3,
                       emit=C_LILY_GLOW, emit_str=8.0)
mat_grass_glow = make_mat('M_GrassGlow', base=C_GRASS_GLOW, roughness=0.4,
                          emit=C_GRASS_GLOW, emit_str=4.0)

# ── Shared mesh templates (built once, instanced many times) ─────────────────
TPL_LEAF_S    = make_icosphere_mesh(1.0, 1, 'TPL_Leaf');     TPL_LEAF_S.materials.append(mat_leaf)
TPL_BLOSSOM_S = make_icosphere_mesh(1.0, 1, 'TPL_Blossom');  TPL_BLOSSOM_S.materials.append(mat_blossom)
TPL_GLOW      = make_icosphere_mesh(1.0, 1, 'TPL_Glow');     TPL_GLOW.materials.append(mat_grass_glow)
TPL_PEBBLE_G  = make_icosphere_mesh(1.0, 2, 'TPL_PebbleG');  TPL_PEBBLE_G.materials.append(mat_pebble)
TPL_PEBBLE_C  = make_icosphere_mesh(1.0, 2, 'TPL_PebbleC');  TPL_PEBBLE_C.materials.append(mat_pebble_c)
TPL_FIRE_G    = make_icosphere_mesh(1.0, 1, 'TPL_FireG');    TPL_FIRE_G.materials.append(mat_fire_g)
TPL_FIRE_C    = make_icosphere_mesh(1.0, 1, 'TPL_FireC');    TPL_FIRE_C.materials.append(mat_fire_c)
TPL_FLOWER    = make_icosphere_mesh(1.0, 1, 'TPL_Flower');   TPL_FLOWER.materials.append(mat_flower)
TPL_LILY_DISC = make_cylinder_mesh(1.0, 0.04, 12, 'TPL_LilyDisc'); TPL_LILY_DISC.materials.append(mat_lily)
TPL_LILY_GLOW = make_icosphere_mesh(1.0, 1, 'TPL_LilyGlow'); TPL_LILY_GLOW.materials.append(mat_lily_c)
TPL_CRY_C     = make_cone_mesh(1.0, 0.0, 1.0, 6, 'TPL_CrysC'); TPL_CRY_C.materials.append(mat_crys_c)
TPL_CRY_M     = make_cone_mesh(1.0, 0.0, 1.0, 6, 'TPL_CrysM'); TPL_CRY_M.materials.append(mat_crys_m)
TPL_STRAND_TIP= make_icosphere_mesh(1.0, 1, 'TPL_StrandTip'); TPL_STRAND_TIP.materials.append(mat_strand)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ GROUND  —  large undulating with displacement                              ║
# ╚════════════════════════════════════════════════════════════════════════════╝
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
ground = bpy.context.active_object; ground.name = 'Ground'
mod_sub = ground.modifiers.new('Sub', 'SUBSURF')
mod_sub.levels = 3; mod_sub.render_levels = 3; mod_sub.subdivision_type = 'SIMPLE'
tex_disp = bpy.data.textures.new('GroundNoise', 'CLOUDS')
tex_disp.noise_scale = 12.0
mod_disp = ground.modifiers.new('Disp', 'DISPLACE')
mod_disp.texture = tex_disp; mod_disp.strength = 0.55
ground.data.materials.append(mat_ground)
smooth_obj(ground)
link_to(ground, C_TERR)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ PATH  —  bezier waypoints, mesh built directly along them                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝
# Hand-tuned waypoints for a winding path from camera to tree
PATH_PTS = [
    Vector(( 0.0, -25, 0.10)),
    Vector((-2.0, -20, 0.12)),
    Vector((-2.8, -15, 0.13)),
    Vector(( 0.0, -10, 0.15)),
    Vector(( 2.5, -5.0,0.13)),
    Vector(( 2.0,  0.0,0.12)),
    Vector(( 0.5,  4.0,0.13)),
    Vector(( 2.5,  7.0,0.15)),
]

def cubic_bezier(p0, p1, p2, p3, t):
    return (1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t**2*p2 + t**3*p3

def smooth_curve_points(ctrl, n_segs=40):
    """Generate dense pts along Catmull-Rom-like curve through ctrl pts."""
    out = []
    for i in range(len(ctrl) - 1):
        p0 = ctrl[i-1] if i > 0 else ctrl[i]
        p1 = ctrl[i]
        p2 = ctrl[i+1]
        p3 = ctrl[i+2] if i+2 < len(ctrl) else ctrl[i+1]
        # convert Catmull-Rom to bezier
        b0 = p1
        b1 = p1 + (p2 - p0) / 6.0
        b2 = p2 - (p3 - p1) / 6.0
        b3 = p2
        for j in range(n_segs):
            t = j / n_segs
            out.append(cubic_bezier(b0, b1, b2, b3, t))
    out.append(ctrl[-1])
    return out

path_pts = smooth_curve_points(PATH_PTS, n_segs=30)

# Path ribbon — quad strip along path, oriented to ground normal
def make_path_ribbon():
    bm = bmesh.new()
    width = 0.55
    verts_l, verts_r = [], []
    for i, p in enumerate(path_pts):
        if i < len(path_pts) - 1:
            tangent = (path_pts[i+1] - p)
        else:
            tangent = (p - path_pts[i-1])
        tangent.z = 0
        tangent.normalize()
        # perpendicular in XY
        perp = Vector((-tangent.y, tangent.x, 0)) * (width / 2)
        vl = bm.verts.new((p.x + perp.x, p.y + perp.y, p.z))
        vr = bm.verts.new((p.x - perp.x, p.y - perp.y, p.z))
        verts_l.append(vl); verts_r.append(vr)
    bm.verts.ensure_lookup_table()
    for i in range(len(path_pts) - 1):
        bm.faces.new([verts_l[i], verts_l[i+1], verts_r[i+1], verts_r[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('PathRibbon_m')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('PathRibbon', me)
    master.objects.link(o)
    o.data.materials.append(mat_path)
    smooth_obj(o)
    link_to(o, C_PATH)
    return o

make_path_ribbon()
log("ground + path ribbon")

# Glowing pebbles along path — instanced from templates (FAST)
for p in path_pts[::4]:
    for _ in range(3):
        ox = p.x + random.uniform(-1.0, 1.0)
        oy = p.y + random.uniform(-0.5, 0.5)
        oz = p.z + random.uniform(0.0, 0.08)
        sz = random.uniform(0.05, 0.09)
        if random.random() < 0.65:
            o = bpy.data.objects.new('Pebble', TPL_PEBBLE_G)
        else:
            o = bpy.data.objects.new('Pebble', TPL_PEBBLE_C)
        o.location = (ox, oy, oz); o.scale = (sz, sz, sz)
        C_PATH.objects.link(o)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ CRYSTAL FORMATIONS  —  glowing spikes along path                           ║
# ╚════════════════════════════════════════════════════════════════════════════╝
def add_crystal_cluster(center, count=5, scale=1.0, mat=mat_crys_c):
    tpl = TPL_CRY_C if mat is mat_crys_c else TPL_CRY_M
    for _ in range(count):
        ang = random.uniform(0, 2*math.pi)
        r = random.uniform(0, 0.35) * scale
        ox = center[0] + r * math.cos(ang)
        oy = center[1] + r * math.sin(ang)
        oz = center[2]
        height = random.uniform(0.30, 0.85) * scale
        radius = random.uniform(0.05, 0.10) * scale
        o = bpy.data.objects.new('Crystal', tpl)
        o.location = (ox, oy, oz + height/2)
        o.scale = (radius, radius, height)
        o.rotation_euler = (random.uniform(-0.15, 0.15),
                            random.uniform(-0.15, 0.15),
                            random.uniform(0, math.pi*2))
        C_CRYSTAL.objects.link(o)

# Crystal clusters — only past midpoint of path (away from camera start)
for i in range(int(len(path_pts) * 0.5), len(path_pts), 8):
    p = path_pts[i]
    side = 1 if random.random() > 0.5 else -1
    cx = p.x + side * random.uniform(1.2, 2.0)
    cy = p.y + random.uniform(-0.6, 0.6)
    mat = mat_crys_c if random.random() < 0.7 else mat_crys_m
    add_crystal_cluster((cx, cy, 0.05),
                        count=random.randint(4, 8),
                        scale=random.uniform(0.7, 1.3), mat=mat)

# Big crystal cluster near tree
add_crystal_cluster((0.5, 4.5, 0.05), count=10, scale=1.4, mat=mat_crys_c)
add_crystal_cluster((4.5, 9.0, 0.05), count=8,  scale=1.2, mat=mat_crys_m)
log("crystals done")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ TREE OF LIFE  —  bigger, with hanging strands                              ║
# ╚════════════════════════════════════════════════════════════════════════════╝
TREE_BASE = Vector((3, 8, 0))

# Trunk (taller, fatter)
bpy.ops.mesh.primitive_cylinder_add(radius=0.85, depth=6.0,
    location=TREE_BASE + Vector((0, 0, 3.0)), vertices=20)
trunk = bpy.context.active_object; trunk.name = 'Tree_Trunk'
trunk.data.materials.append(mat_bark)
# Taper
for v in trunk.data.vertices:
    if v.co.z > 1.5:
        f = (3.0 - v.co.z) / 4.5
        v.co.x *= 0.45 + f * 0.55
        v.co.y *= 0.45 + f * 0.55
smooth_obj(trunk)
link_to(trunk, C_TREE)
log("trunk done")

# Roots — flared base
for ri in range(6):
    a = 2*math.pi*ri/6 + random.uniform(-0.2, 0.2)
    end = TREE_BASE + Vector((math.cos(a)*1.6, math.sin(a)*1.6, 0.05))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=1.6, vertices=8,
        location=(TREE_BASE + end)/2 + Vector((0,0,0.1)))
    root = bpy.context.active_object; root.name=f'Root_{ri}'
    direction = end - TREE_BASE
    root.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    root.data.materials.append(mat_bark)
    smooth_obj(root)
    link_to(root, C_TREE)

# Branches
def make_branch(start, end, r0, r1, name='Branch'):
    bm = bmesh.new()
    seg = 8
    direction = end - start
    length = direction.length
    if length < 0.001: bm.free(); return None
    z = direction.normalized()
    helper = Vector((1,0,0)) if abs(z.x) < 0.9 else Vector((0,1,0))
    x = z.cross(helper).normalized()
    y = z.cross(x).normalized()
    nrings = 6
    rings = []
    for ri in range(nrings + 1):
        t = ri / nrings
        center = start + direction * t
        radius = r0 + (r1 - r0) * t
        ring = []
        for si in range(seg):
            ang = 2 * math.pi * si / seg
            p = center + (x * math.cos(ang) + y * math.sin(ang)) * radius
            ring.append(bm.verts.new(p))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for ri in range(nrings):
        for si in range(seg):
            a = rings[ri][si];   b = rings[ri][(si+1) % seg]
            c = rings[ri+1][si]; d = rings[ri+1][(si+1) % seg]
            bm.faces.new([a, b, d, c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name+'_m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    master.objects.link(o)
    o.data.materials.append(mat_bark)
    smooth_obj(o)
    link_to(o, C_TREE)
    return o

branch_data = []
n_main = 12
top = TREE_BASE + Vector((0, 0, 5.6))
for i in range(n_main):
    ang  = 2*math.pi * i / n_main + random.uniform(-0.15, 0.15)
    tilt = random.uniform(0.40, 0.78)
    length = random.uniform(3.5, 5.0)
    end = top + Vector((math.cos(ang)*length*math.sqrt(1-tilt*0.5),
                        math.sin(ang)*length*math.sqrt(1-tilt*0.5),
                        length * tilt))
    make_branch(top, end, 0.32, 0.08, name=f'MainBranch_{i}')
    branch_data.append((top, end))
    n_sec = random.randint(2, 4)
    for j in range(n_sec):
        t = random.uniform(0.55, 0.95)
        base = top.lerp(end, t)
        ang2 = ang + random.uniform(-0.9, 0.9)
        tilt2 = random.uniform(0.35, 0.85)
        l2 = random.uniform(1.0, 1.8)
        e2 = base + Vector((math.cos(ang2)*l2*math.sqrt(1-tilt2*0.5),
                            math.sin(ang2)*l2*math.sqrt(1-tilt2*0.5),
                            l2 * tilt2))
        make_branch(base, e2, 0.09, 0.03, name=f'Branch_{i}_{j}')
        branch_data.append((base, e2))

# Leaf clusters — instanced (FAST)
def add_leaf_cluster(center, radius=0.6, count=18, mat=mat_leaf, sz=(0.04,0.10)):
    tpl = TPL_BLOSSOM_S if mat is mat_blossom else TPL_LEAF_S
    for _ in range(count):
        u = random.uniform(-1, 1); theta = random.uniform(0, 2*math.pi)
        r = radius * (random.random()**0.5)
        x = r * math.sqrt(1-u*u) * math.cos(theta)
        y = r * math.sqrt(1-u*u) * math.sin(theta)
        z = r * u
        s = random.uniform(*sz)
        o = bpy.data.objects.new('Leaf', tpl)
        o.location = (center.x + x, center.y + y, center.z + z)
        o.scale = (s, s, s)
        C_TREE.objects.link(o)

# Leaves at branch tips
for start, end in branch_data:
    add_leaf_cluster(end, radius=0.95, count=24, mat=mat_leaf, sz=(0.08,0.16))
    if random.random() < 0.30:
        add_leaf_cluster(end + Vector((random.uniform(-0.4,0.4),
                         random.uniform(-0.4,0.4), random.uniform(-0.2,0.2))),
                         radius=0.40, count=10, mat=mat_blossom, sz=(0.05,0.09))

# Mid-branch leaf coverage (denser tree)
for start, end in branch_data:
    if random.random() < 0.55:
        mid = start.lerp(end, random.uniform(0.4, 0.7))
        add_leaf_cluster(mid, radius=0.55, count=12, mat=mat_leaf, sz=(0.06,0.10))

# Big crown halo
add_leaf_cluster(TREE_BASE + Vector((0, 0, 8.5)),
                 radius=3.0, count=180, mat=mat_leaf, sz=(0.10,0.20))
log(f"branches+leaves done, objs={len(bpy.data.objects)}")

# Hanging cyan strands (willow tendrils) — built directly as bmesh tubes (fast)
def add_strand(top_pt, length=2.0, segs=8, radius=0.012):
    bm = bmesh.new()
    sway_x = random.uniform(-0.3, 0.3)
    sway_y = random.uniform(-0.3, 0.3)
    sides = 4   # cheap cross-section
    rings = []
    for i in range(segs + 1):
        t = i / segs
        cx = top_pt.x + sway_x * math.sin(t * math.pi) + random.uniform(-0.08, 0.08)
        cy = top_pt.y + sway_y * math.sin(t * math.pi) + random.uniform(-0.08, 0.08)
        cz = top_pt.z - length * t
        ring = []
        r = radius * (1.0 - 0.4 * t)
        for s in range(sides):
            ang = 2 * math.pi * s / sides
            ring.append(bm.verts.new((cx + r*math.cos(ang),
                                       cy + r*math.sin(ang), cz)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(segs):
        for s in range(sides):
            a = rings[i][s];   b = rings[i][(s+1)%sides]
            c = rings[i+1][s]; d = rings[i+1][(s+1)%sides]
            bm.faces.new([a, b, d, c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('Strand_m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('Strand', me)
    master.objects.link(o)
    o.data.materials.append(mat_strand)
    smooth_obj(o)
    link_to(o, C_TREE)
    # add a glowing dot at the tip for fairy-light feel (instanced)
    tip_z = top_pt.z - length
    tip_x = top_pt.x + sway_x
    tip_y = top_pt.y + sway_y
    g = bpy.data.objects.new('StrandTip', TPL_STRAND_TIP)
    g.location = (tip_x, tip_y, tip_z)
    g.scale = (0.05, 0.05, 0.05)
    C_TREE.objects.link(g)

# add ~ 30 hanging strands from outer branch tips
outer_ends = [end for s, end in branch_data if (end - TREE_BASE).length > 4.0]
random.shuffle(outer_ends)
for end in outer_ends[:30]:
    if random.random() < 0.75:
        for _ in range(random.randint(1, 2)):
            length = random.uniform(1.6, 3.0)
            add_strand(end + Vector((random.uniform(-0.15,0.15),
                                      random.uniform(-0.15,0.15), -0.1)),
                       length=length, segs=8)
log(f"strands done, objs={len(bpy.data.objects)}")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ GROUND GLOW PATCHES — sparkly mystical grass                               ║
# ╚════════════════════════════════════════════════════════════════════════════╝
N_GLOW = 120
for _ in range(N_GLOW):
    rad = random.uniform(0, 22)
    a   = random.uniform(0, 2*math.pi)
    gx  = math.cos(a) * rad
    gy  = math.sin(a) * rad
    if random.random() < 0.30:
        gx = TREE_BASE.x + random.uniform(-5, 5)
        gy = TREE_BASE.y + random.uniform(-5, 5)
    sz = random.uniform(0.018, 0.04)
    o = bpy.data.objects.new('GlowPatch', TPL_GLOW)
    o.location = (gx, gy, 0.04); o.scale = (sz, sz, sz)
    C_FLORA.objects.link(o)
log(f"glow patches done, objs={len(bpy.data.objects)}")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ FLOWERS scattered                                                          ║
# ╚════════════════════════════════════════════════════════════════════════════╝
def add_flower(loc, scale=1.0):
    c = bpy.data.objects.new('FlowerCenter', TPL_FLOWER)
    c.location = loc
    s = 0.04*scale; c.scale = (s, s, s)
    C_FLORA.objects.link(c)
    for i in range(5):
        a = 2*math.pi*i/5
        px = loc[0] + math.cos(a)*0.08*scale
        py = loc[1] + math.sin(a)*0.08*scale
        p = bpy.data.objects.new('FlowerPetal', TPL_FLOWER)
        p.location = (px, py, loc[2])
        ps = 0.05*scale
        p.scale = (ps, ps, ps*0.4)
        C_FLORA.objects.link(p)

for _ in range(35):
    a = random.uniform(0, 2*math.pi); r = random.uniform(1.5, 5.5)
    fx = TREE_BASE.x + math.cos(a)*r
    fy = TREE_BASE.y + math.sin(a)*r
    add_flower((fx, fy, 0.05), scale=random.uniform(0.7, 1.4))
for p in path_pts[::4]:
    for side in (-1, 1):
        if random.random() < 0.55:
            fx = p.x + side * random.uniform(0.8, 1.6)
            fy = p.y + random.uniform(-0.5, 0.5)
            add_flower((fx, fy, 0.05), scale=random.uniform(0.6, 1.0))
log(f"flowers done, objs={len(bpy.data.objects)}")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ WATER  —  mirror plane with subtle wave displacement                       ║
# ╚════════════════════════════════════════════════════════════════════════════╝
bpy.ops.mesh.primitive_plane_add(size=50, location=(-22, 8, 0.04))
water = bpy.context.active_object; water.name = 'Water'
sub_w = water.modifiers.new('Sub','SUBSURF'); sub_w.levels=2; sub_w.render_levels=2
tex_w = bpy.data.textures.new('WaterNoise', 'CLOUDS'); tex_w.noise_scale = 1.5
disp_w = water.modifiers.new('Disp','DISPLACE')
disp_w.texture = tex_w; disp_w.strength = 0.04
water.data.materials.append(mat_water)
smooth_obj(water); link_to(water, C_TERR)

# Lily pads (instanced)
for _ in range(18):
    lx = -22 + random.uniform(-15, 15)
    ly = 8  + random.uniform(-15, 15)
    r  = random.uniform(0.35, 0.55)
    p = bpy.data.objects.new('LilyPad', TPL_LILY_DISC)
    p.location = (lx, ly, 0.07); p.scale = (r, r, 1)
    C_FLORA.objects.link(p)
    g = bpy.data.objects.new('LilyGlow', TPL_LILY_GLOW)
    g.location = (lx, ly, 0.10); g.scale = (0.06, 0.06, 0.06)
    C_FLORA.objects.link(g)
log(f"water+lily done, objs={len(bpy.data.objects)}")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ STAR DOME  +  CRESCENT MOON                                                ║
# ╚════════════════════════════════════════════════════════════════════════════╝
bpy.ops.mesh.primitive_ico_sphere_add(radius=200, subdivisions=4, location=(0, 0, 0))
dome = bpy.context.active_object; dome.name = 'StarDome'
me = dome.data
b = bmesh.new(); b.from_mesh(me); b.normal_update()
for f in b.faces: f.normal_flip()
b.to_mesh(me); b.free()
mat_dome = bpy.data.materials.new('M_StarDome'); mat_dome.use_nodes = True
nt = mat_dome.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
emit = nt.nodes.new('ShaderNodeEmission')
mix  = nt.nodes.new('ShaderNodeMixRGB')
voro = nt.nodes.new('ShaderNodeTexVoronoi')
ramp = nt.nodes.new('ShaderNodeValToRGB')
texc = nt.nodes.new('ShaderNodeTexCoord')
gradient = nt.nodes.new('ShaderNodeTexGradient')
mapv = nt.nodes.new('ShaderNodeMapping')
mapv.inputs['Rotation'].default_value[0] = math.radians(90)
gradient.gradient_type = 'SPHERICAL'
voro.inputs['Scale'].default_value = 80.0
voro.feature = 'F1'
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[0].color    = (1, 1, 1, 1)
ramp.color_ramp.elements[1].position = 0.035
ramp.color_ramp.elements[1].color    = (0, 0, 0, 1)
bg_ramp = nt.nodes.new('ShaderNodeValToRGB')
bg_ramp.color_ramp.elements[0].position = 0.0
bg_ramp.color_ramp.elements[0].color    = (0.001, 0.005, 0.018, 1)
bg_ramp.color_ramp.elements[1].position = 1.0
bg_ramp.color_ramp.elements[1].color    = (0.0005, 0.001, 0.005, 1)
nt.links.new(texc.outputs['Generated'], mapv.inputs['Vector'])
nt.links.new(mapv.outputs['Vector'], gradient.inputs['Vector'])
nt.links.new(gradient.outputs['Color'], bg_ramp.inputs['Fac'])
nt.links.new(texc.outputs['Generated'], voro.inputs['Vector'])
nt.links.new(voro.outputs['Distance'], ramp.inputs['Fac'])
mix.blend_type = 'ADD'; mix.inputs['Fac'].default_value = 1.0
nt.links.new(bg_ramp.outputs['Color'], mix.inputs['Color1'])
nt.links.new(ramp.outputs['Color'],     mix.inputs['Color2'])
nt.links.new(mix.outputs['Color'], emit.inputs['Color'])
emit.inputs['Strength'].default_value = 1.5
nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
dome.data.materials.append(mat_dome); smooth_obj(dome); link_to(dome, C_WORLD)

# Crescent moon: sphere - cutter sphere with bigger offset (so cut reads)
MOON_POS = Vector((6, 38, 22))
MOON_R   = 4.5
bpy.ops.mesh.primitive_uv_sphere_add(radius=MOON_R, location=MOON_POS,
                                      segments=48, ring_count=24)
moon = bpy.context.active_object; moon.name = 'Moon'
moon.data.materials.append(mat_moon); smooth_obj(moon); link_to(moon, C_FX)

CUTTER_OFFSET = Vector((2.6, -1.4, 0.6))
bpy.ops.mesh.primitive_uv_sphere_add(radius=MOON_R, location=MOON_POS + CUTTER_OFFSET,
                                      segments=32, ring_count=16)
cutter = bpy.context.active_object; cutter.name = 'MoonCutter'
bm_mod = moon.modifiers.new('CresCut', 'BOOLEAN')
bm_mod.object = cutter
bm_mod.operation = 'DIFFERENCE'
bm_mod.solver = 'FAST'
# Apply boolean and remove the cutter so render is clean
for ob in bpy.data.objects: ob.select_set(False)
bpy.context.view_layer.objects.active = moon
moon.select_set(True)
bpy.ops.object.modifier_apply(modifier='CresCut')
bpy.data.objects.remove(cutter, do_unlink=True)
log("moon crescent applied")

# Moon halo — small ring just outside the moon (does not occlude crescent)
bpy.ops.mesh.primitive_uv_sphere_add(radius=MOON_R*1.10, location=MOON_POS,
                                      segments=24, ring_count=12)
halo = bpy.context.active_object; halo.name='MoonHalo'
mat_halo = make_mat('M_MoonHalo', base=C_MOON, roughness=1.0,
                    emit=C_MOON, emit_str=0.6, alpha=0.06)
halo.data.materials.append(mat_halo); smooth_obj(halo); link_to(halo, C_FX)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ MOUNTAINS  —  silhouette + faint peak glow                                 ║
# ╚════════════════════════════════════════════════════════════════════════════╝
def add_mountain_ridge(name, y, base_z, scale_h=1.0, mat=mat_mtn):
    bm = bmesh.new()
    width = 250; n = 50
    pts_top = []; pts_bot = []
    for i in range(n + 1):
        x = -width/2 + width * i/n
        h = (8 + 5*math.sin(x*0.04 + 1.2) + 3*math.sin(x*0.11 + 0.5)
             + 2*math.sin(x*0.27 - 0.7)) * scale_h
        pts_top.append((x, y, base_z + h))
        pts_bot.append((x, y, base_z - 1))
    vt = [bm.verts.new(p) for p in pts_top]
    vb = [bm.verts.new(p) for p in pts_bot]
    bm.verts.ensure_lookup_table()
    for i in range(n):
        bm.faces.new([vt[i], vt[i+1], vb[i+1], vb[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name+'_m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); master.objects.link(o)
    o.data.materials.append(mat); link_to(o, C_MTN)
    return o

# Three layers (parallax depth)
add_mountain_ridge('Mtn_Far',  y=70, base_z=0,   scale_h=1.4, mat=mat_mtn_pk)
add_mountain_ridge('Mtn_Mid',  y=45, base_z=0,   scale_h=1.0, mat=mat_mtn)
add_mountain_ridge('Mtn_Near', y=30, base_z=0,   scale_h=0.7, mat=mat_mtn)
log("mountains done")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ FIREFLIES                                                                  ║
# ╚════════════════════════════════════════════════════════════════════════════╝
N_FIRE = 100
for _ in range(N_FIRE):
    fx = random.uniform(-18, 18)
    fy = random.uniform(-22, 25)
    fz = random.uniform(0.5, 7.5)
    if random.random() < 0.45:
        fx = TREE_BASE.x + random.uniform(-4, 4)
        fy = TREE_BASE.y + random.uniform(-4, 4)
        fz = random.uniform(1.0, 7.5)
    sz = random.uniform(0.025, 0.05)
    tpl = TPL_FIRE_G if random.random() < 0.55 else TPL_FIRE_C
    f = bpy.data.objects.new('Firefly', tpl)
    f.location = (fx, fy, fz); f.scale = (sz, sz, sz)
    C_FIRE.objects.link(f)
log(f"fireflies done, objs={len(bpy.data.objects)}")

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ LIGHTS                                                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝
bpy.ops.object.light_add(type='SUN', location=(8, 38, 28))
moon_l = bpy.context.active_object; moon_l.name = 'MoonLight'
moon_l.data.energy = 0.8
moon_l.data.color  = (0.55, 0.70, 1.00)
moon_l.data.angle  = math.radians(2)
moon_dir = (TREE_BASE - Vector(moon_l.location))
moon_l.rotation_euler = moon_dir.to_track_quat('-Z', 'Y').to_euler()
link_to(moon_l, C_FX)

# Volumetric god-rays light (spot pointing down from moon area)
bpy.ops.object.light_add(type='SPOT', location=(6, 32, 24))
god = bpy.context.active_object; god.name = 'GodRay'
god.data.energy = 800
god.data.color  = (0.55, 0.75, 1.00)
god.data.spot_size = math.radians(50)
god.data.spot_blend = 0.4
god.data.shadow_soft_size = 1.0
god_dir = (TREE_BASE + Vector((0,0,4))) - Vector(god.location)
god.rotation_euler = god_dir.to_track_quat('-Z', 'Y').to_euler()
link_to(god, C_FX)

# Soft ambient bottom fill
bpy.ops.object.light_add(type='AREA', location=(0, 0, 8))
amb = bpy.context.active_object; amb.name = 'AmbientFill'
amb.data.energy = 30
amb.data.size   = 35
amb.data.color  = (0.30, 0.55, 1.00)
amb.rotation_euler = (math.radians(180), 0, 0)
link_to(amb, C_FX)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ WORLD                                                                      ║
# ╚════════════════════════════════════════════════════════════════════════════╝
world = bpy.data.worlds.new('VR_World'); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.0008, 0.0015, 0.005, 1)
bg.inputs['Strength'].default_value = 0.05

# Volumetric fog
bpy.ops.mesh.primitive_cube_add(size=120, location=(0, 5, 5))
fog = bpy.context.active_object; fog.name = 'FogVolume'
fog.scale = (1.0, 1.0, 0.30)
mat_fog = bpy.data.materials.new('M_Fog'); mat_fog.use_nodes = True
nt2 = mat_fog.node_tree; nt2.nodes.clear()
out2 = nt2.nodes.new('ShaderNodeOutputMaterial')
vol  = nt2.nodes.new('ShaderNodeVolumeScatter')
vol.inputs['Color'].default_value     = (0.45, 0.65, 1.0, 1)
vol.inputs['Density'].default_value   = 0.022
vol.inputs['Anisotropy'].default_value = 0.4
nt2.links.new(vol.outputs['Volume'], out2.inputs['Volume'])
fog.data.materials.append(mat_fog)
fog.display_type = 'WIRE'
link_to(fog, C_WORLD)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ CAMERA                                                                     ║
# ╚════════════════════════════════════════════════════════════════════════════╝
cam_data = bpy.data.cameras.new('VR_Cam')
cam_data.lens = 22
cam_data.clip_end = 500
cam = bpy.data.objects.new('VR_Cam', cam_data)
master.objects.link(cam)
cam.location = (-1, -22, 2.4)
target = TREE_BASE + Vector((0, 0, 5.0))
direction = target - Vector(cam.location)
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
link_to(cam, C_FX)

# ╔════════════════════════════════════════════════════════════════════════════╗
# ║ COMPOSITOR — bloom + glare                                                 ║
# ╚════════════════════════════════════════════════════════════════════════════╝
scene.use_nodes = True
ctree = scene.node_tree; ctree.nodes.clear()
rl    = ctree.nodes.new('CompositorNodeRLayers')
bloom = ctree.nodes.new('CompositorNodeGlare')
glare = ctree.nodes.new('CompositorNodeGlare')
comp  = ctree.nodes.new('CompositorNodeComposite')

bloom.glare_type = 'BLOOM'
bloom.threshold  = 2.0
bloom.size       = 7
bloom.mix        = -0.6     # -1 = no glare, +1 = full glare; mostly original

glare.glare_type = 'FOG_GLOW'
glare.threshold  = 3.5
glare.size       = 6
glare.mix        = -0.7     # very subtle haze around bright spots

ctree.links.new(rl.outputs['Image'],     bloom.inputs['Image'])
ctree.links.new(bloom.outputs['Image'],  glare.inputs['Image'])
ctree.links.new(glare.outputs['Image'],  comp.inputs['Image'])

# ── Save .blend ───────────────────────────────────────────────────────────────
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print(f"✓ Saved {BLEND}")

# ── Preview render ────────────────────────────────────────────────────────────
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = PREVIEW
scene.eevee.taa_render_samples = 64
bpy.ops.render.render(write_still=True)
print(f"✓ Preview rendered: {PREVIEW}")

# Stats
total_tris = 0; total_objs = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data:
        total_objs += 1
        for p in o.data.polygons:
            total_tris += max(0, len(p.vertices) - 2)
print(f"Mesh objects: {total_objs}   Total tris: {total_tris}")
