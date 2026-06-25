"""Stage 1 – Premium GLSL-inspired material overhaul (Blender 4.5 LTS)"""
import bpy
import math

def clear_nodes(mat):
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    return mat.node_tree.nodes, mat.node_tree.links

def make_blade_premium(mat_name, base_rgb, rim_rgb,
                       metallic=0.88, roughness=0.10,
                       coat=0.65, thin_film_thick=180.0):
    mat = bpy.data.materials.get(mat_name)
    if not mat:
        print(f"  SKIP – material {mat_name} not found"); return
    nodes, links = clear_nodes(mat)

    out  = nodes.new('ShaderNodeOutputMaterial');  out.location  = (700,  0)
    pb   = nodes.new('ShaderNodeBsdfPrincipled');  pb.location   = (-80,  0)
    lw   = nodes.new('ShaderNodeLayerWeight');     lw.location   = (-420,-180)
    mr   = nodes.new('ShaderNodeMapRange');        mr.location   = (-220,-180)

    r, g, b = base_rgb
    pb.inputs['Base Color'].default_value         = (r, g, b, 1.0)
    pb.inputs['Metallic'].default_value           = metallic
    pb.inputs['Roughness'].default_value          = roughness
    pb.inputs['Anisotropic'].default_value        = 0.55
    pb.inputs['Anisotropic Rotation'].default_value = 0.08
    pb.inputs['Coat Weight'].default_value        = coat
    pb.inputs['Coat Roughness'].default_value     = 0.05
    pb.inputs['Thin Film Thickness'].default_value = thin_film_thick   # iridescence
    pb.inputs['Thin Film IOR'].default_value       = 1.55

    er, eg, eb = rim_rgb
    pb.inputs['Emission Color'].default_value     = (er, eg, eb, 1.0)
    # Emission strength driven by Fresnel facing factor
    lw.inputs['Blend'].default_value              = 0.22
    mr.inputs['From Min'].default_value           = 0.0
    mr.inputs['From Max'].default_value           = 1.0
    mr.inputs['To Min'].default_value             = 0.0
    mr.inputs['To Max'].default_value             = 2.5     # peak rim glow

    links.new(lw.outputs['Facing'],       mr.inputs['Value'])
    links.new(mr.outputs['Result'],       pb.inputs['Emission Strength'])
    links.new(pb.outputs['BSDF'],         out.inputs['Surface'])
    print(f"  Premium shader -> {mat_name}")

make_blade_premium('Navy',
    base_rgb=(0.02, 0.07, 0.42), rim_rgb=(0.12, 0.40, 1.00),
    metallic=0.90, roughness=0.09, coat=0.70, thin_film_thick=160)

make_blade_premium('LightBlue',
    base_rgb=(0.04, 0.46, 0.90), rim_rgb=(0.25, 0.80, 1.00),
    metallic=0.75, roughness=0.11, coat=0.50, thin_film_thick=200)

make_blade_premium('Gold',
    base_rgb=(0.82, 0.60, 0.03), rim_rgb=(1.00, 0.88, 0.22),
    metallic=0.96, roughness=0.07, coat=0.80, thin_film_thick=120)

# ── Premium text materials ────────────────────────────────────────────────
def upgrade_text_mat(mat_name, base_rgb, emit_rgb, emit_str=0.5):
    mat = bpy.data.materials.get(mat_name)
    if not mat:
        return
    nodes, links = clear_nodes(mat)
    out = nodes.new('ShaderNodeOutputMaterial'); out.location = (500, 0)
    pb  = nodes.new('ShaderNodeBsdfPrincipled'); pb.location  = (-80, 0)
    r, g, b = base_rgb
    pb.inputs['Base Color'].default_value       = (r, g, b, 1.0)
    pb.inputs['Metallic'].default_value         = 0.82
    pb.inputs['Roughness'].default_value        = 0.09
    pb.inputs['Coat Weight'].default_value      = 0.60
    pb.inputs['Coat Roughness'].default_value   = 0.04
    er, eg, eb = emit_rgb
    pb.inputs['Emission Color'].default_value   = (er, eg, eb, 1.0)
    pb.inputs['Emission Strength'].default_value = emit_str
    links.new(pb.outputs['BSDF'], out.inputs['Surface'])

upgrade_text_mat('TrigunMat',  (0.02,0.07,0.40), (0.10,0.35,1.00), 0.45)
upgrade_text_mat('AIMat',      (0.04,0.46,0.90), (0.20,0.70,1.00), 0.65)

# Innovations text — try both possible mat name forms
for mname in ['Text_Innovations_mat', 'Text_Innovations']:
    upgrade_text_mat(mname, (0.82,0.60,0.03), (1.00,0.88,0.20), 0.50)

# ── Shadow catcher under text ─────────────────────────────────────────────
existing = bpy.data.objects.get('TextShadowCatcher')
if not existing:
    bpy.ops.mesh.primitive_plane_add(size=9, location=(0, -2.9, 0.005))
    sc = bpy.context.active_object
    sc.name = 'TextShadowCatcher'
    sc.is_shadow_catcher = True
    sc.visible_camera    = True
    sc.visible_diffuse   = False

# ── Animated circuit pulse via drivers ───────────────────────────────────
def animate_circuit_pulse(mat_name, phase):
    mat = bpy.data.materials.get(mat_name)
    if not mat: return
    for node in mat.node_tree.nodes:
        if node.type == 'EMISSION':
            try:
                fc = node.inputs['Strength'].driver_add('default_value')
                drv = fc.driver
                drv.type = 'SCRIPTED'
                drv.expression = f"1.0 + 2.2 * (0.5 + 0.5*sin(frame*0.20 + {phase:.3f}))"
                print(f"  Driver added to {mat_name}")
            except Exception as e:
                print(f"  Driver skip {mat_name}: {e}")
            break

animate_circuit_pulse('NavyCircuit', 0.0)
animate_circuit_pulse('GoldCircuit', 2.094)
animate_circuit_pulse('BlueCircuit', 4.189)

print("Stage 1 done – premium shaders applied")
