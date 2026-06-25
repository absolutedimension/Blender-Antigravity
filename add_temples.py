"""
Append the Free Temple Pack 2 assets into vr_scene.blend, place them
strategically along the path, add emission lamps, save + re-export GLB.
"""
import bpy, os, time, math, random
from mathutils import Vector, Euler
random.seed(13)

T0 = time.time()
def log(m): print(f"[{time.time()-T0:6.2f}s] {m}", flush=True)

VR_BLEND   = os.path.expanduser('~/Documents/Blender-Antigravity/vr_scene.blend')
TEMPLE_PK  = os.path.expanduser('~/Downloads/Free Temple Pack 2.blend')
GLB_OUT    = os.path.expanduser('~/Documents/Blender-Antigravity/SacredForest.glb')
PREVIEW    = os.path.expanduser('~/Documents/Blender-Antigravity/vr_scene_preview.png')

# 1. Open VR scene
bpy.ops.wm.open_mainfile(filepath=VR_BLEND)
log(f"opened vr_scene.blend  objs={len(bpy.data.objects)}")

scene = bpy.context.scene

# 2. Append all top-level temple objects from the pack
WANT = {
    'Temple Large', 'Temple Small', 'Temple Arch',
    'Temple Pillar', 'Temple Stairs', 'Forest Tree Stump',
}

with bpy.data.libraries.load(TEMPLE_PK, link=False) as (src_data, dst_data):
    available = list(src_data.objects)
    log(f"pack contains: {available[:20]}{'...' if len(available)>20 else ''}")
    dst_data.objects = [n for n in available if any(w in n for w in WANT) or n in WANT]

# Link to scene
appended = []
for o in dst_data.objects:
    if o is None: continue
    scene.collection.objects.link(o)
    appended.append(o)
log(f"appended {len(appended)} temple objects: {[o.name for o in appended]}")

# 3. Build a placement plan — find each by partial-name match
def find_obj(*needles):
    """Return the first appended object whose name contains all given needles."""
    for o in appended:
        if all(n.lower() in o.name.lower() for n in needles):
            return o
    return None

# Collection for temples
if 'C_Temples' in [c.name for c in bpy.data.collections]:
    pass
else:
    c_temple = bpy.data.collections.new('11_Temples')
    scene.collection.children.link(c_temple)

c_temple = bpy.data.collections['11_Temples']

def place(obj, pos, rot_z_deg=0, scale=1.0, name=None):
    if obj is None: return None
    # Move to temple collection (un-link from current collections first)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    c_temple.objects.link(obj)
    if name: obj.name = name
    obj.location = pos
    obj.rotation_euler = Euler((0, 0, math.radians(rot_z_deg)), 'XYZ')
    obj.scale = (scale, scale, scale)
    return obj

# Strategic placements
temple_large  = find_obj('Temple', 'Large')
temple_small  = find_obj('Temple', 'Small')
temple_arch   = find_obj('Temple', 'Arch')
temple_stairs = find_obj('Temple', 'Stairs')
temple_pillar = find_obj('Temple', 'Pillar')
tree_stump    = find_obj('Forest', 'Stump')

log(f"matches: large={bool(temple_large)} small={bool(temple_small)} "
    f"arch={bool(temple_arch)} stairs={bool(temple_stairs)} "
    f"pillar={bool(temple_pillar)} stump={bool(tree_stump)}")

# Move the existing tree out of the way (off to the left)
old_tree_objs = [o for o in bpy.data.objects
                 if o.name.startswith(('Tree_', 'MainBranch', 'Branch_',
                                        'Kala_', 'Root_', 'Strand', 'StrandTip'))
                 or o.name.startswith('SF_M_Leaf') or o.name == 'SF_M_Bark'
                 or o.name == 'SF_M_GoldLight' and 'Kala' in o.name]
# Just shift tree-of-life root system to a side position
TREE_OFFSET = Vector((-12.0, -2.0, 0.0))
for o in bpy.data.objects:
    if o.name.startswith(('Tree_', 'MainBranch', 'Branch_', 'Kala_',
                           'Root_', 'Strand', 'Leaf', 'StrandTip',
                           'SF_M_Leaf', 'SF_M_Blossom', 'SF_M_Strand')):
        o.location = o.location + TREE_OFFSET
log("shifted Tree of Life to (-12, -2, 0) area")

# Place Temple Large at end of path (destination)
if temple_large:
    place(temple_large, Vector((3.0, 18.0, 0.0)), rot_z_deg=180, scale=1.2,
          name='Temple_Large')

# Place Temple Stairs at base of Temple Large (between path end & temple)
if temple_stairs:
    place(temple_stairs, Vector((3.0, 14.5, 0.0)), rot_z_deg=180, scale=1.0,
          name='Temple_Stairs')

# Temple Arch — gateway near spawn (user walks under)
if temple_arch:
    place(temple_arch, Vector((0.0, -8.0, 0.0)), rot_z_deg=0, scale=1.1,
          name='Temple_Arch_Gateway')

# Temple Small — secondary shrine off to the right
if temple_small:
    place(temple_small, Vector((9.0, 5.0, 0.0)), rot_z_deg=-30, scale=0.85,
          name='Temple_Small')

# Temple Pillars — duplicate to make 4 ruins along the path
if temple_pillar:
    pillar_positions = [
        (Vector((-3.5,  -2.0, 0)), -15),
        (Vector(( 3.0,   2.0, 0)),  10),
        (Vector((-3.5,   8.0, 0)), -25),
        (Vector(( 4.5,  12.0, 0)),  20),
    ]
    place(temple_pillar, pillar_positions[0][0], pillar_positions[0][1],
          0.9, name='Temple_Pillar_0')
    for i, (pos, rot) in enumerate(pillar_positions[1:], start=1):
        # Duplicate via data-block instance
        dup = temple_pillar.copy()
        dup.data = temple_pillar.data       # share mesh
        c_temple.objects.link(dup)
        dup.location = pos
        dup.rotation_euler = Euler((0, 0, math.radians(rot)), 'XYZ')
        dup.scale = (0.9, 0.9, 0.9)
        dup.name = f'Temple_Pillar_{i}'

# Tree stumps — scatter 5 around path & forest
if tree_stump:
    stump_positions = [
        Vector(( 5.0, -10.0, 0.0)),
        Vector((-6.0,  -4.0, 0.0)),
        Vector(( 7.0,   1.0, 0.0)),
        Vector((-8.0,   8.0, 0.0)),
        Vector(( 8.0,  16.0, 0.0)),
    ]
    place(tree_stump, stump_positions[0], random.randint(0, 360), 0.8,
          name='Forest_Stump_0')
    for i, pos in enumerate(stump_positions[1:], start=1):
        dup = tree_stump.copy()
        dup.data = tree_stump.data
        c_temple.objects.link(dup)
        dup.location = pos
        dup.rotation_euler = Euler((0, 0, math.radians(random.randint(0, 360))), 'XYZ')
        dup.scale = (0.8 + random.uniform(-0.1, 0.15),) * 3
        dup.name = f'Forest_Stump_{i}'

log("temple/stump layout complete")

# 4. Add gold emission lamp orbs along the temples (so they glow at night)
def make_emission_mat(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    pbr = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(pbr.outputs['BSDF'], out.inputs['Surface'])
    pbr.inputs['Base Color'].default_value = (*color, 1)
    pbr.inputs['Roughness'].default_value = 0.4
    pbr.inputs['Emission Color'].default_value = (*color, 1)
    pbr.inputs['Emission Strength'].default_value = strength
    return m

mat_lamp_gold = make_emission_mat('M_TempleLampGold', (1.00, 0.78, 0.30), 12.0)
mat_lamp_warm = make_emission_mat('M_TempleLampWarm', (1.00, 0.55, 0.15), 9.0)

# Lamp template
import bmesh
def make_icosphere_mesh(radius, name):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radius)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

TPL_LAMP_GOLD = make_icosphere_mesh(1.0, 'TPL_LampGold')
TPL_LAMP_GOLD.materials.append(mat_lamp_gold)
TPL_LAMP_WARM = make_icosphere_mesh(1.0, 'TPL_LampWarm')
TPL_LAMP_WARM.materials.append(mat_lamp_warm)

# Lamp positions — flank temples + arch
lamp_specs = [
    # Around Temple Large entrance — 4 lamps
    (Vector(( 1.4, 13.5, 0.95)), 'gold', 0.10),
    (Vector(( 4.6, 13.5, 0.95)), 'gold', 0.10),
    (Vector(( 0.6, 16.0, 1.50)), 'warm', 0.13),
    (Vector(( 5.4, 16.0, 1.50)), 'warm', 0.13),
    # Around the Arch gateway — 2 lamps
    (Vector((-1.6, -8.0, 1.50)), 'gold', 0.10),
    (Vector(( 1.6, -8.0, 1.50)), 'gold', 0.10),
    # Temple Small entrance — 2 lamps
    (Vector(( 8.0,  4.0, 0.85)), 'gold', 0.08),
    (Vector((10.0,  6.0, 0.85)), 'gold', 0.08),
    # Pillar tops — small lamps on each
    (Vector((-3.5,  -2.0, 1.85)), 'warm', 0.07),
    (Vector(( 3.0,   2.0, 1.85)), 'warm', 0.07),
    (Vector((-3.5,   8.0, 1.85)), 'warm', 0.07),
    (Vector(( 4.5,  12.0, 1.85)), 'warm', 0.07),
]
for pos, kind, sz in lamp_specs:
    tpl = TPL_LAMP_GOLD if kind == 'gold' else TPL_LAMP_WARM
    o = bpy.data.objects.new('Lamp', tpl)
    o.location = pos
    o.scale = (sz, sz, sz)
    c_temple.objects.link(o)
log(f"placed {len(lamp_specs)} lamp orbs")

# 5. Reposition camera to capture new layout (temple-large in center)
cam = bpy.data.objects.get('Cam') or bpy.data.objects.get('VR_Cam')
if cam is None:
    cam_data = bpy.data.cameras.new('VR_Cam')
    cam_data.lens = 22; cam_data.clip_end = 500
    cam = bpy.data.objects.new('VR_Cam', cam_data)
    scene.collection.objects.link(cam)
cam.location = Vector((-2.0, -16.0, 2.4))
target = Vector((3.0, 18.0, 5.0))   # aim at top of Temple Large
direction = target - Vector(cam.location)
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
log("camera repositioned to frame Temple Large")

# 6. Stats + save
total_objs = sum(1 for o in bpy.data.objects if o.type == 'MESH')
total_tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data:
        for p in o.data.polygons:
            total_tris += max(0, len(p.vertices) - 2)
log(f"FINAL: {total_objs} mesh objs, {total_tris} tris")

bpy.ops.wm.save_as_mainfile(filepath=VR_BLEND)
log(f"saved {VR_BLEND}")

# 7. Render preview
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = PREVIEW
scene.eevee.taa_render_samples = 64
bpy.ops.render.render(write_still=True)
log(f"preview rendered: {PREVIEW}")
