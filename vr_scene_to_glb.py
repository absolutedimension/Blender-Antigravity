"""
Export vr_scene.blend → optimised GLB for Quest 3 / Unity URP.
Steps:
  1. Apply all modifiers
  2. Make object data unique (un-share template meshes — required before joins)
  3. Join all mesh objects per material → drops ~3000 draw calls to ~14
  4. Recalculate normals + smooth
  5. Export as glTF 2.0 binary (.glb) with materials embedded
"""
import bpy, os, sys, time
from mathutils import Vector

T0 = time.time()
def log(m): print(f"[{time.time()-T0:6.2f}s] {m}", flush=True)

BLEND_IN  = os.path.expanduser('~/Documents/Blender-Antigravity/vr_scene.blend')
GLB_OUT   = os.path.expanduser('~/Documents/Blender-Antigravity/SacredForest.glb')
BLEND_OPT = os.path.expanduser('~/Documents/Blender-Antigravity/vr_scene_optimised.blend')

# Open the source file
bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
log(f"opened {BLEND_IN}")

scene = bpy.context.scene

# Drop the FogVolume (volumetric isn't portable to GLB / mobile URP)
for n in ('FogVolume','StarDome','GodRay','MoonLight','AmbientFill','VR_Cam'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
log(f"removed non-portable items, objs={len(bpy.data.objects)}")

# 1. Apply all modifiers on every mesh object
def apply_mods(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception as e:
            print(f"  apply fail {obj.name}.{mod.name}: {e}")
    obj.select_set(False)

bpy.ops.object.select_all(action='DESELECT')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.modifiers:
        apply_mods(o)
log("applied modifiers")

# 2. Make object data single-user (un-share templates so we can join)
bpy.ops.object.select_all(action='SELECT')
for o in bpy.data.objects:
    if o.type == 'MESH':
        bpy.context.view_layer.objects.active = o
        break
bpy.ops.object.make_single_user(object=True, obdata=True)
bpy.ops.object.select_all(action='DESELECT')
log("made object-data single-user")

# 3. Group objects by primary material name and join
groups = {}
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.data is None: continue
    if not o.data.materials or o.data.materials[0] is None:
        key = '__no_mat__'
    else:
        key = o.data.materials[0].name
    groups.setdefault(key, []).append(o)
log(f"groups by material: {len(groups)}")

joined_objs = []
for matname, objs in groups.items():
    if not objs: continue
    if len(objs) == 1:
        joined_objs.append(objs[0])
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    target = objs[0]
    bpy.context.view_layer.objects.active = target
    target.name = f"SF_{matname}"
    try:
        bpy.ops.object.join()
        joined_objs.append(target)
    except Exception as e:
        print(f"  join fail for '{matname}': {e}")
        joined_objs.extend(objs)
log(f"joined → {len(joined_objs)} mesh objects")

# 4. Recalculate normals & smooth
for o in joined_objs:
    if o.type != 'MESH': continue
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.editmode_toggle()
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.editmode_toggle()
    for p in o.data.polygons: p.use_smooth = True
log("normals recalculated, shading smoothed")

# Stats
total_tris = 0; total_objs = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data:
        total_objs += 1
        for p in o.data.polygons:
            total_tris += max(0, len(p.vertices) - 2)
log(f"FINAL: {total_objs} draw-call objects, {total_tris} tris")

# Save optimised .blend (for future re-export / inspection)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OPT)
log(f"saved {BLEND_OPT}")

# 5. Export GLB
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    export_apply=True,
    export_yup=True,                      # Unity uses Y-up
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_extras=True,
    export_lights=False,
    export_cameras=False,
    use_visible=True,
    use_active_collection=False,
    export_animations=False,
    export_skins=False,
    export_morph=False,
    export_def_bones=False,
    export_optimize_animation_size=False,
)
log(f"exported {GLB_OUT}")

# File size
sz = os.path.getsize(GLB_OUT)
print(f"GLB size: {sz/1024/1024:.2f} MB")
