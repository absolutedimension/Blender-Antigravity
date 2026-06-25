import bpy
import math
import bmesh

# ─── Materials ───────────────────────────────────────────────────────────────
def make_mat(name, r, g, b, metallic=0.70, roughness=0.18):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value   = (r, g, b, 1.0)
    bsdf.inputs['Metallic'].default_value     = metallic
    bsdf.inputs['Roughness'].default_value    = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 1.0
    return mat

mat_navy  = make_mat('Navy',      0.02, 0.07, 0.40, metallic=0.75)
mat_blue  = make_mat('LightBlue', 0.05, 0.48, 0.88, metallic=0.55)
mat_gold  = make_mat('Gold',      0.82, 0.62, 0.04, metallic=0.90, roughness=0.12)

# ─── Blade geometry ──────────────────────────────────────────────────────────
def tri_radius(angle, R=1.85):
    a = angle % (2 * math.pi)
    a_rel = (a - math.pi / 2) % (2 * math.pi / 3)
    a_rel -= math.pi / 3
    cos_face = math.cos(math.pi / 6)
    return R * cos_face / max(math.cos(a_rel), 0.001)

def blade_pts(start_angle, n_arc=48, n_cap=10, inner_r=0.50, tri_R=1.85):
    pts = []
    a0   = start_angle
    a60  = start_angle + math.pi / 3
    a120 = start_angle + 2 * math.pi / 3

    # Outer arc along triangle boundary
    for i in range(n_arc):
        t = i / (n_arc - 1)
        a = a0 + t * (a120 - a0)
        r = tri_radius(a, tri_R)
        pts.append((r * math.cos(a), r * math.sin(a)))

    # Right cap: outer[a120] -> inner[a60]
    ox = tri_radius(a120, tri_R) * math.cos(a120)
    oy = tri_radius(a120, tri_R) * math.sin(a120)
    ix = inner_r * math.cos(a60)
    iy = inner_r * math.sin(a60)
    for i in range(1, n_cap):
        t = i / n_cap
        bx = ox + t * (ix - ox)
        by = oy + t * (iy - oy)
        bulge = 4 * t * (1 - t) * 0.18
        d = math.hypot(bx, by)
        if d:
            bx += bulge * bx / d
            by += bulge * by / d
        pts.append((bx, by))

    # Inner arc: inner[a60] -> inner[a0] (clockwise)
    for i in range(n_arc):
        t = i / (n_arc - 1)
        a = a60 - t * math.pi / 3
        pts.append((inner_r * math.cos(a), inner_r * math.sin(a)))

    # Left cap: inner[a0] -> outer[a0]
    ix = inner_r * math.cos(a0)
    iy = inner_r * math.sin(a0)
    ox = tri_radius(a0, tri_R) * math.cos(a0)
    oy = tri_radius(a0, tri_R) * math.sin(a0)
    for i in range(1, n_cap):
        t = i / n_cap
        bx = ix + t * (ox - ix)
        by = iy + t * (oy - iy)
        bulge = 4 * t * (1 - t) * 0.15
        d = math.hypot(bx, by)
        if d:
            bx += bulge * bx / d
            by += bulge * by / d
        pts.append((bx, by))

    return pts

def pts_to_object(name, pts2d, mat, z_offset, thickness=0.32):
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, z_offset)) for x, y in pts2d]
    bm.verts.ensure_lookup_table()
    bm.faces.new(bot)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    res = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    top_verts = [v for v in res['geom'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top_verts, vec=(0, 0, thickness))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj

# ─── Build three blades ──────────────────────────────────────────────────────
blade_configs = [
    ('Blade_Navy', mat_navy, math.radians(90),  0.06),
    ('Blade_Gold', mat_gold, math.radians(210), 0.03),
    ('Blade_Blue', mat_blue, math.radians(330), 0.0),
]

for bname, bmat, bangle, bz in blade_configs:
    pts = blade_pts(bangle)
    pts_to_object(bname, pts, bmat, bz)

# ─── Camera ──────────────────────────────────────────────────────────────────
cam_data = bpy.data.cameras.new('Camera')
cam_data.lens = 50
cam_obj  = bpy.data.objects.new('Camera', cam_data)
cam_obj.location = (0, 0, 9.5)
cam_obj.rotation_euler = (0, 0, 0)
bpy.context.scene.collection.objects.link(cam_obj)
bpy.context.scene.camera = cam_obj

# ─── Lighting ────────────────────────────────────────────────────────────────
bpy.ops.object.light_add(type='AREA', location=(3, -4, 6))
key = bpy.context.active_object
key.data.energy = 600
key.data.size   = 3.0
key.data.color  = (1.0, 0.95, 0.85)
key.rotation_euler = (math.radians(40), 0, math.radians(30))

bpy.ops.object.light_add(type='AREA', location=(-4, 3, 5))
fill = bpy.context.active_object
fill.data.energy = 250
fill.data.size   = 4.0
fill.data.color  = (0.7, 0.85, 1.0)

bpy.ops.object.light_add(type='SPOT', location=(0, 5, 3))
rim = bpy.context.active_object
rim.data.energy = 300
rim.data.spot_size = math.radians(60)
rim.rotation_euler = (math.radians(-60), math.pi, 0)

# ─── World ───────────────────────────────────────────────────────────────────
world = bpy.context.scene.world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value    = (0.03, 0.04, 0.10, 1.0)
bg.inputs['Strength'].default_value = 0.4

# ─── Render settings ─────────────────────────────────────────────────────────
scene = bpy.context.scene
scene.render.engine           = 'CYCLES'
scene.cycles.samples          = 128
scene.render.resolution_x     = 1080
scene.render.resolution_y     = 1080
scene.render.film_transparent = True

print("TrigunAI Innovations logo 3D model created successfully!")
