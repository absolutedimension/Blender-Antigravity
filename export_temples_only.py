"""
Export ONLY the Free Temple Pack 2 assets — strategically positioned, decimated,
and decorated with emission lamp orbs — as a single Quest-friendly GLB.

Output: ~/Documents/Blender-Antigravity/SacredForestTemples.glb
        ~/Documents/Blender-Antigravity/temples_preview.png

This GLB is designed to be dropped into the user's existing Unity SampleScene,
either as a child of SacredForest_Root or at world origin.  All temple
positions are relative to (0, 0, 0) and pre-arranged in a coherent layout.
"""
import bpy, bmesh, os, time, math, random
from mathutils import Vector, Euler
random.seed(13)

T0 = time.time()
def log(m): print(f"[{time.time()-T0:6.2f}s] {m}", flush=True)

TEMPLE_PK = os.path.expanduser('~/Downloads/Free Temple Pack 2.blend')
OUT_DIR   = os.path.expanduser('~/Documents/Blender-Antigravity/')
GLB_OUT   = OUT_DIR + 'SacredForestTemples.glb'
PREVIEW   = OUT_DIR + 'temples_preview.png'

# 1. Start a clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look           = 'Medium High Contrast'
scene.view_settings.exposure       = 1.4
log("clean scene initialised")

# 2. Append temple objects from the pack
WANT_PARTIAL = ('Temple Large', 'Temple Small', 'Temple Arch',
                'Temple Pillar', 'Temple Stairs', 'Forest Tree Stump')

with bpy.data.libraries.load(TEMPLE_PK, link=False) as (src, dst):
    avail = list(src.objects)
    log(f"pack has {len(avail)} objects (top): {avail[:8]}{'...' if len(avail)>8 else ''}")
    dst.objects = [n for n in avail if any(w in n for w in WANT_PARTIAL)]

appended = []
for o in dst.objects:
    if o is None: continue
    scene.collection.objects.link(o)
    appended.append(o)
log(f"appended {len(appended)}: {[o.name for o in appended]}")

def find(*needles):
    for o in appended:
        if all(n.lower() in o.name.lower() for n in needles):
            return o
    return None

temple_large  = find('Temple', 'Large')
temple_small  = find('Temple', 'Small')
temple_arch   = find('Temple', 'Arch')
temple_stairs = find('Temple', 'Stairs')
temple_pillar = find('Temple', 'Pillar')
tree_stump    = find('Forest', 'Stump')

# 3. Place each piece in its planned position (origin = SacredForest_Root)
def place(obj, pos, rot_z=0, scale=1.0, name=None):
    if obj is None: return None
    if name: obj.name = name
    obj.location = Vector(pos)
    obj.rotation_euler = Euler((0, 0, math.radians(rot_z)), 'XYZ')
    obj.scale = (scale, scale, scale)
    return obj

placed = []
o = place(temple_large,  (3.0, 18.0, 0.0), rot_z=180, scale=1.15, name='Temple_Large')
if o: placed.append(o)
o = place(temple_stairs, (3.0, 14.5, 0.0), rot_z=180, scale=1.0,  name='Temple_Stairs')
if o: placed.append(o)
o = place(temple_arch,   (0.0, -8.0, 0.0), rot_z=0,   scale=1.10, name='Temple_Arch_Gateway')
if o: placed.append(o)
o = place(temple_small,  (9.0,  5.0, 0.0), rot_z=-30, scale=0.85, name='Temple_Small')
if o: placed.append(o)

# Pillars: position the original + duplicate for the rest
if temple_pillar:
    pillar_specs = [
        ((-3.5,  -2.0, 0.0), -15),
        (( 3.0,   2.0, 0.0),  10),
        ((-3.5,   8.0, 0.0), -25),
        (( 4.5,  12.0, 0.0),  20),
    ]
    o = place(temple_pillar, pillar_specs[0][0], pillar_specs[0][1], 0.9,
              name='Temple_Pillar_0')
    placed.append(o)
    for i, (pos, rot) in enumerate(pillar_specs[1:], start=1):
        dup = temple_pillar.copy()
        dup.data = temple_pillar.data
        scene.collection.objects.link(dup)
        place(dup, pos, rot, 0.9, name=f'Temple_Pillar_{i}')
        placed.append(dup)

# Stumps: 5 scattered
if tree_stump:
    stump_pos = [
        ( 5.0, -10.0, 0.0),
        (-6.0,  -4.0, 0.0),
        ( 7.0,   1.0, 0.0),
        (-8.0,   8.0, 0.0),
        ( 8.0,  16.0, 0.0),
    ]
    o = place(tree_stump, stump_pos[0], random.randint(0, 360), 0.85,
              name='Forest_Stump_0')
    placed.append(o)
    for i, p in enumerate(stump_pos[1:], start=1):
        dup = tree_stump.copy()
        dup.data = tree_stump.data
        scene.collection.objects.link(dup)
        place(dup, p, random.randint(0, 360),
              0.80 + random.uniform(-0.1, 0.15), name=f'Forest_Stump_{i}')
        placed.append(dup)
log(f"placed {len(placed)} temple/stump pieces")

# 4. Make every duplicated mesh single-user (so we can apply modifiers/transforms),
#    then decimate every imported mesh to hit Quest budget.
bpy.ops.object.select_all(action='DESELECT')
for o in placed:
    if o.type == 'MESH':
        o.select_set(True)
if placed:
    bpy.context.view_layer.objects.active = next(o for o in placed if o.type == 'MESH')
bpy.ops.object.make_single_user(object=True, obdata=True)
bpy.ops.object.select_all(action='DESELECT')
log("made temple meshes single-user")

DECIMATE_RATIO = 0.30   # keep 30% of faces
for o in placed:
    if o.type != 'MESH': continue
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = o.modifiers.new('Decim', 'DECIMATE')
    mod.ratio = DECIMATE_RATIO
    bpy.ops.object.modifier_apply(modifier='Decim')
    o.select_set(False)
log(f"decimated all to ratio={DECIMATE_RATIO}")

# 5. Add emission lamp orbs along temples (the "alive at night" effect)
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

def make_iso_mesh(r, name):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

TPL_LAMP_G = make_iso_mesh(1.0, 'TPL_LampG'); TPL_LAMP_G.materials.append(mat_lamp_gold)
TPL_LAMP_W = make_iso_mesh(1.0, 'TPL_LampW'); TPL_LAMP_W.materials.append(mat_lamp_warm)

lamp_specs = [
    # Around Temple Large entrance
    (( 1.4, 13.5, 0.95), 'gold', 0.10),
    (( 4.6, 13.5, 0.95), 'gold', 0.10),
    (( 0.6, 16.0, 1.50), 'warm', 0.13),
    (( 5.4, 16.0, 1.50), 'warm', 0.13),
    # Arch gateway
    ((-1.6, -8.0, 1.50), 'gold', 0.10),
    (( 1.6, -8.0, 1.50), 'gold', 0.10),
    # Temple Small
    (( 8.0,  4.0, 0.85), 'gold', 0.08),
    ((10.0,  6.0, 0.85), 'gold', 0.08),
    # Pillar tops
    ((-3.5,  -2.0, 1.85), 'warm', 0.07),
    (( 3.0,   2.0, 1.85), 'warm', 0.07),
    ((-3.5,   8.0, 1.85), 'warm', 0.07),
    (( 4.5,  12.0, 1.85), 'warm', 0.07),
]
for pos, kind, sz in lamp_specs:
    tpl = TPL_LAMP_G if kind == 'gold' else TPL_LAMP_W
    o = bpy.data.objects.new('TempleLamp', tpl)
    o.location = Vector(pos)
    o.scale = (sz, sz, sz)
    scene.collection.objects.link(o)
log(f"placed {len(lamp_specs)} lamp orbs")

# 5b. Resize all textures to max 1024×1024 — temple pack ships 4K/8K maps
#     which is overkill for Quest and inflates GLB to ~150 MB.
MAX_TEX = 1024
resized = 0
for img in list(bpy.data.images):
    if img is None or img.size[0] == 0: continue
    w, h = img.size[0], img.size[1]
    if w > MAX_TEX or h > MAX_TEX:
        nw = min(MAX_TEX, w)
        nh = min(MAX_TEX, h)
        try:
            img.scale(nw, nh)
            resized += 1
        except Exception as e:
            print(f"  failed to scale {img.name}: {e}")
log(f"resized {resized} textures to ≤{MAX_TEX}px")

# 6. Group everything under a single empty for clean Unity import
empty = bpy.data.objects.new('SacredForestTemples', None)
scene.collection.objects.link(empty)
for o in scene.collection.objects:
    if o is empty: continue
    if o.parent is None:
        o.parent = empty
log("parented all under SacredForestTemples empty")

# 7. Stats
total_objs = sum(1 for o in bpy.data.objects if o.type == 'MESH')
total_tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data:
        for p in o.data.polygons:
            total_tris += max(0, len(p.vertices) - 2)
log(f"FINAL: {total_objs} mesh objs, {total_tris} tris  (Quest budget 300K)")

# 8. Quick lighting + camera so the preview looks like night
world = bpy.data.worlds.new('PreviewWorld'); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value = (0.005, 0.012, 0.030, 1)
bg.inputs['Strength'].default_value = 0.4

bpy.ops.object.light_add(type='SUN', location=(8, 38, 25))
moon_l = bpy.context.active_object
moon_l.data.energy = 1.5; moon_l.data.color = (0.55, 0.70, 1.0)
moon_l.rotation_euler = (Vector((3, 8, 0)) - Vector(moon_l.location)).to_track_quat('-Z','Y').to_euler()

cam_data = bpy.data.cameras.new('PreviewCam'); cam_data.lens = 22; cam_data.clip_end = 500
cam = bpy.data.objects.new('PreviewCam', cam_data); scene.collection.objects.link(cam)
cam.location = Vector((-6, -28, 6.0))   # pull way back + slightly elevated
target = Vector((3, 14, 4.0))
cam.rotation_euler = (target - Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
scene.camera = cam

# 9. Compositor bloom
scene.use_nodes = True
ctree = scene.node_tree; ctree.nodes.clear()
rl = ctree.nodes.new('CompositorNodeRLayers')
bl = ctree.nodes.new('CompositorNodeGlare'); bl.glare_type='BLOOM'
bl.threshold=2.0; bl.size=7; bl.mix=-0.6
comp = ctree.nodes.new('CompositorNodeComposite')
ctree.links.new(rl.outputs['Image'], bl.inputs['Image'])
ctree.links.new(bl.outputs['Image'], comp.inputs['Image'])

scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = PREVIEW
scene.eevee.taa_render_samples = 32
bpy.ops.render.render(write_still=True)
log(f"preview rendered: {PREVIEW}")

# 10. Hide the camera + light from GLB export (Unity has its own)
moon_l.hide_viewport = True; moon_l.hide_render = True
cam.hide_viewport = True; cam.hide_render = True

# 11. Export GLB
bpy.ops.object.select_all(action='DESELECT')
empty.select_set(True)
for o in empty.children_recursive:
    o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    use_selection=True,
    export_apply=True,
    export_yup=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_lights=False,
    export_cameras=False,
    export_animations=False,
    export_skins=False,
    export_morph=False,
)
sz = os.path.getsize(GLB_OUT) / 1024 / 1024
log(f"GLB exported: {GLB_OUT}  ({sz:.2f} MB)")
