"""Stage 3 – EEVEE Next + compositor FX (Blender 4.5 LTS compatible)"""
import bpy, os

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
eevee = scene.eevee

eevee.taa_render_samples        = 64
eevee.use_shadows               = True
eevee.shadow_resolution_scale   = 1.0
eevee.use_gtao                  = True
eevee.gtao_distance             = 0.5
eevee.use_raytracing            = True          # SSR via ray tracing

# ── World: deep navy gradient ─────────────────────────────────────────────
world = scene.world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
wn.clear()
w_out = wn.new('ShaderNodeOutputWorld')
w_bg  = wn.new('ShaderNodeBackground')
w_bg.inputs['Color'].default_value    = (0.01, 0.02, 0.07, 1.0)
w_bg.inputs['Strength'].default_value = 0.5
wl.new(w_bg.outputs['Background'], w_out.inputs['Surface'])

# ── Compositor ────────────────────────────────────────────────────────────
scene.use_nodes = True
tree    = scene.node_tree
cn      = tree.nodes
cl      = tree.links
cn.clear()

rl      = cn.new('CompositorNodeRLayers');   rl.location      = (-900, 0)

# ① Bloom (glare BLOOM)
bloom   = cn.new('CompositorNodeGlare');     bloom.location   = (-650, 0)
bloom.glare_type  = 'BLOOM'
bloom.threshold   = 0.45
bloom.size        = 8
bloom.quality     = 'HIGH'
bloom.mix         = 0.18

# ② Star streaks on bright tips
streak  = cn.new('CompositorNodeGlare');     streak.location  = (-400, 150)
streak.glare_type  = 'STREAKS'
streak.threshold   = 1.1
streak.streaks     = 4
streak.angle_offset = 0.20
streak.size        = 6
streak.quality     = 'MEDIUM'
streak.mix         = 0.05

add_glare = cn.new('CompositorNodeMixRGB');  add_glare.location = (-150, 60)
add_glare.blend_type = 'ADD'
add_glare.inputs['Fac'].default_value = 0.6

# ③ Color Balance – cinematic grade
cb      = cn.new('CompositorNodeColorBalance'); cb.location = (100, 0)
cb.correction_method = 'ASC_CDL'
cb.lift  = (0.96, 0.97, 1.04)   # cool shadows
cb.gamma = (1.01, 1.00, 0.98)
cb.gain  = (1.06, 1.02, 0.93)   # warm highlights

# ④ Vignette
ellipse = cn.new('CompositorNodeEllipseMask'); ellipse.location = (100,-320)
ellipse.width  = 0.78
ellipse.height = 0.78
blur_v  = cn.new('CompositorNodeBlur');        blur_v.location  = (300,-320)
blur_v.size_x  = 90;  blur_v.size_y = 90;  blur_v.use_relative = False
inv_v   = cn.new('CompositorNodeInvert');      inv_v.location   = (500,-320)
mix_v   = cn.new('CompositorNodeMixRGB');      mix_v.location   = (600, 0)
mix_v.blend_type = 'MULTIPLY'
mix_v.inputs['Fac'].default_value = 0.72

# ⑤ Chromatic aberration
lens    = cn.new('CompositorNodeLensdist');    lens.location    = (820, 0)
lens.inputs['Distort'].default_value    = -0.016
lens.inputs['Dispersion'].default_value =  0.010

# ⑥ Output
comp    = cn.new('CompositorNodeComposite');   comp.location    = (1050, 0)
viewer  = cn.new('CompositorNodeViewer');      viewer.location  = (1050,-200)

# Wire up
cl.new(rl.outputs['Image'],          bloom.inputs['Image'])
cl.new(bloom.outputs['Image'],       add_glare.inputs['Image'])
cl.new(bloom.outputs['Image'],       streak.inputs['Image'])
cl.new(streak.outputs['Image'],      add_glare.inputs[2])
cl.new(add_glare.outputs['Image'],   cb.inputs['Image'])
cl.new(cb.outputs['Image'],          mix_v.inputs['Image'])
cl.new(ellipse.outputs['Mask'],      blur_v.inputs['Image'])
cl.new(blur_v.outputs['Image'],      inv_v.inputs['Color'])
cl.new(inv_v.outputs['Color'],       mix_v.inputs['Image_001'])
cl.new(mix_v.outputs['Image'],       lens.inputs['Image'])
cl.new(lens.outputs['Image'],        comp.inputs['Image'])
cl.new(lens.outputs['Image'],        viewer.inputs['Image'])

# ── Render output ─────────────────────────────────────────────────────────
out_dir = '/Users/deepakkumarrai/Documents/Blender-Antigravity/animation_frames/'
os.makedirs(out_dir, exist_ok=True)
scene.render.filepath                    = out_dir
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x               = 1080
scene.render.resolution_y               = 1080
scene.render.film_transparent            = False

print("Stage 3 done – EEVEE Next + bloom/vignette/aberration compositor ready")
print(f"Engine: {scene.render.engine}  |  {scene.frame_end} frames")
