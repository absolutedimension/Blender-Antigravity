"""Generate a Blender Python script from logo analysis parameters."""
import math
import textwrap


def generate_script(params: dict, output_glb: str) -> str:
    """Return a complete Blender Python script as a string."""
    c = params["colors"]
    p_rgb = c["primary"]
    s_rgb = c["secondary"]
    a_rgb = c["accent"]
    bg_rgb = c["background"]

    brand = params["brand_name"].replace("'", "\\'")
    tagline = params["tagline"].replace("'", "\\'")
    roughness = params["roughness"]
    metallic = params["metallic"]
    emit_str = params["emit_strength"]
    split_idx = params["text_split"]["split_index"]

    output_glb_escaped = output_glb.replace("\\", "/")

    script = f"""
import bpy, bmesh, math, os

# ── Reset scene ──────────────────────────────────────────────────────────────
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for block in list(bpy.data.meshes) + list(bpy.data.materials) + list(bpy.data.curves):
    bpy.data.batch_remove([block])

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end   = 240
scene.render.fps  = 24

# ── Materials ────────────────────────────────────────────────────────────────
def make_mat(name, base, rim, metallic={metallic:.3f}, roughness={roughness:.3f}, coat=0.65, film=180.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial'); out.location = (700, 0)
    pb  = nodes.new('ShaderNodeBsdfPrincipled'); pb.location  = (-80, 0)
    lw  = nodes.new('ShaderNodeLayerWeight');    lw.location  = (-420, -180)
    mr  = nodes.new('ShaderNodeMapRange');       mr.location  = (-220, -180)
    pb.inputs['Base Color'].default_value      = (*base, 1.0)
    pb.inputs['Metallic'].default_value        = metallic
    pb.inputs['Roughness'].default_value       = roughness
    pb.inputs['Anisotropic'].default_value     = 0.55
    pb.inputs['Coat Weight'].default_value     = coat
    pb.inputs['Coat Roughness'].default_value  = 0.05
    pb.inputs['Thin Film Thickness'].default_value = film
    pb.inputs['Thin Film IOR'].default_value       = 1.55
    pb.inputs['Emission Color'].default_value  = (*rim, 1.0)
    lw.inputs['Blend'].default_value           = 0.22
    mr.inputs['To Max'].default_value          = {emit_str:.2f}
    links.new(lw.outputs['Facing'], mr.inputs['Value'])
    links.new(mr.outputs['Result'], pb.inputs['Emission Strength'])
    links.new(pb.outputs['BSDF'],   out.inputs['Surface'])
    return mat

mat_navy = make_mat('Navy',      {tuple(p_rgb)}, {tuple([min(c*3,1) for c in s_rgb])}, film=160)
mat_blue = make_mat('LightBlue', {tuple(s_rgb)}, {tuple([min(c*2,1) for c in s_rgb])}, metallic=0.75, film=200)
mat_gold = make_mat('Gold',      {tuple(a_rgb)}, {tuple([min(c*1.3,1) for c in a_rgb])}, metallic=0.96, roughness=0.07, film=120)

# ── Triskelion geometry ───────────────────────────────────────────────────────
def tri_radius(angle, R=1.85):
    a = angle % (2 * math.pi)
    a_rel = (a - math.pi/6) % (2*math.pi/3) - math.pi/3
    cos_face = math.cos(math.pi/6)
    return R * cos_face / max(math.cos(a_rel), 0.001)

def blade_pts(start_angle, n_arc=48, n_cap=10, inner_r=0.50, tri_R=1.85):
    pts = []
    sweep = 2 * math.pi / 3 - 0.08
    for i in range(n_arc):
        a = start_angle + (sweep * i / (n_arc - 1))
        r = tri_radius(a, tri_R)
        pts.append((r * math.cos(a), r * math.sin(a)))
    end_a = start_angle + sweep
    for i in range(n_cap):
        t = i / (n_cap - 1)
        r = tri_radius(end_a, tri_R) * (1 - t) + inner_r * t
        pts.append((r * math.cos(end_a), r * math.sin(end_a)))
    for i in range(n_arc):
        a = end_a - (sweep * i / (n_arc - 1))
        pts.append((inner_r * math.cos(a), inner_r * math.sin(a)))
    for i in range(n_cap):
        t = i / (n_cap - 1)
        r = inner_r * (1 - t) + tri_radius(start_angle, tri_R) * t
        pts.append((r * math.cos(start_angle), r * math.sin(start_angle)))
    return pts

def pts_to_object(name, pts2d, mat, z_offset, thickness=0.32):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new((x, y, z_offset)) for x, y in pts2d]
    bm.verts.ensure_lookup_table()
    face = bm.faces.new(verts)
    face.normal_update()
    if face.normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=[face])
    bmesh.ops.extrude_face_region(bm, geom=[face])
    new_verts = [v for v in bm.verts if v.co.z == z_offset]
    for v in new_verts:
        v.co.z += thickness
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

blade_configs = [
    ('Blade_Navy', mat_navy, math.radians(90),  0.06),
    ('Blade_Gold', mat_gold, math.radians(210), 0.03),
    ('Blade_Blue', mat_blue, math.radians(330), 0.0),
]
blade_objs = []
for bname, bmat, start_a, z_off in blade_configs:
    pts = blade_pts(start_a)
    obj = pts_to_object(bname, pts, bmat, z_off)
    blade_objs.append(obj)

# ── Base platform ─────────────────────────────────────────────────────────────
bpy.ops.mesh.primitive_cylinder_add(radius=2.0, depth=0.12, location=(0, 0, -0.10))
base = bpy.context.active_object
base.name = 'BasePlatform'
mat_base = bpy.data.materials.new('BaseMat')
mat_base.use_nodes = True
mat_base.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*{tuple(bg_rgb)}, 1.0)
mat_base.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value   = 0.70
mat_base.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value  = 0.30
base.data.materials.append(mat_base)

# ── Text ─────────────────────────────────────────────────────────────────────
brand_name = '{brand}'
tagline_text = '{tagline}'

def add_text_obj(body, name, location, size, mat_slots, split_at=-1):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    tf  = obj.data
    tf.body  = body
    tf.size  = size
    tf.align_x = 'CENTER'
    tf.extrude = 0.04
    tf.bevel_depth = 0.005
    for m in mat_slots:
        obj.data.materials.append(m)
    if split_at > 0 and len(mat_slots) > 1:
        for i in range(len(body)):
            tf.body_format[i].material_index = 0 if i < split_at else 1
    return obj

# Brand name text (two-color if split_index provided)
mat_text_primary  = make_mat('TextPrimary', {tuple(p_rgb)}, {tuple(s_rgb)}, metallic=0.82, roughness=0.09, coat=0.60, film=160)
mat_text_secondary = make_mat('TextSecondary', {tuple(s_rgb)}, {tuple([min(c*1.5,1) for c in s_rgb])}, metallic=0.75, roughness=0.11, coat=0.50, film=200)

if brand_name:
    add_text_obj(brand_name, 'Text_Brand', (0, -2.45, 0.05), 0.52,
                 [mat_text_primary, mat_text_secondary],
                 split_at={split_idx})

if tagline_text:
    mat_text_accent = make_mat('TextAccent', {tuple(a_rgb)}, {tuple([min(c*1.3,1) for c in a_rgb])}, metallic=0.82, roughness=0.09, coat=0.60, film=120)
    add_text_obj(tagline_text, 'Text_Tagline', (0, -3.05, 0.05), 0.28,
                 [mat_text_accent], split_at=-1)

# ── Lighting ──────────────────────────────────────────────────────────────────
bpy.ops.object.light_add(type='AREA', location=(3, -3, 6))
key = bpy.context.active_object; key.name = 'KeyLight'
key.data.energy = 800; key.data.size = 3.0
key.data.color = (0.95, 0.97, 1.0)

bpy.ops.object.light_add(type='AREA', location=(-4, 2, 4))
fill = bpy.context.active_object; fill.name = 'FillLight'
fill.data.energy = 300; fill.data.size = 4.0
fill.data.color  = (0.2, 0.4, 1.0)

bpy.ops.object.light_add(type='SPOT', location=(0, 0, 7))
top = bpy.context.active_object; top.name = 'TopLight'
top.data.energy = 600; top.data.spot_size = math.radians(40)
top.data.color  = (1.0, 0.98, 0.90)

# ── Camera ────────────────────────────────────────────────────────────────────
bpy.ops.object.camera_add(location=(0, 0, 12))
cam = bpy.context.active_object; cam.name = 'Camera'
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 8.5
cam.rotation_euler = (0, 0, 0)

# ── World ─────────────────────────────────────────────────────────────────────
world = scene.world
world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
wn.clear()
w_out = wn.new('ShaderNodeOutputWorld')
w_bg  = wn.new('ShaderNodeBackground')
w_bg.inputs['Color'].default_value    = (*{tuple(bg_rgb)}, 1.0)
w_bg.inputs['Strength'].default_value = 0.4
wl.new(w_bg.outputs['Background'], w_out.inputs['Surface'])

# ── Animation ─────────────────────────────────────────────────────────────────
pivot_empty = bpy.data.objects.new('LogoPivot', None)
bpy.context.collection.objects.link(pivot_empty)
pivot_empty.location = (0, 0, 0.16)

for obj in blade_objs + [base]:
    obj.parent = pivot_empty
    obj.matrix_parent_inverse = pivot_empty.matrix_world.inverted()

# Slow rotation
scene.frame_set(1)
pivot_empty.rotation_euler = (0, 0, 0)
pivot_empty.keyframe_insert('rotation_euler', frame=1)
scene.frame_set(240)
pivot_empty.rotation_euler = (0, 0, math.radians(120))
pivot_empty.keyframe_insert('rotation_euler', frame=240)
if pivot_empty.animation_data and pivot_empty.animation_data.action:
    for fc in pivot_empty.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# Blade assembly
delays = {{'Blade_Navy': 1, 'Blade_Gold': 12, 'Blade_Blue': 24}}
for blade_name, delay in delays.items():
    obj = bpy.data.objects.get(blade_name)
    if not obj: continue
    final_z = obj.location.z
    arrive  = 42 + delay
    settle  = arrive + 10
    scene.frame_set(1)
    obj.location.z = final_z - 5.0
    obj.scale = (0, 0, 0)
    obj.keyframe_insert('location', frame=1)
    obj.keyframe_insert('scale',    frame=1)
    scene.frame_set(arrive)
    obj.location.z = final_z + 0.18
    obj.scale = (1.04, 1.04, 1.04)
    obj.keyframe_insert('location', frame=arrive)
    obj.keyframe_insert('scale',    frame=arrive)
    scene.frame_set(settle)
    obj.location.z = final_z
    obj.scale = (1.0, 1.0, 1.0)
    obj.keyframe_insert('location', frame=settle)
    obj.keyframe_insert('scale',    frame=settle)

scene.frame_set(1)

# ── Export GLB ────────────────────────────────────────────────────────────────
out_path = r'{output_glb_escaped}'
os.makedirs(os.path.dirname(out_path), exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format='GLB',
    export_animations=True,
    export_materials='EXPORT',
)
print(f"GLB exported: {{out_path}}")
"""
    return textwrap.dedent(script).strip()
