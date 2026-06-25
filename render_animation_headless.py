"""
Headless Blender animation render script.
Run via: blender --background trigun_logo.blend --python render_animation_headless.py
"""
import bpy, os, math
from mathutils import Euler

scene = bpy.context.scene
out_dir = os.path.expanduser('~/Documents/Blender-Antigravity/trigun-logo-output/frames/')
os.makedirs(out_dir, exist_ok=True)

# Dark background
world = scene.world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
if bg:
    bg.inputs['Color'].default_value    = (0.005, 0.002, 0.015, 1)
    bg.inputs['Strength'].default_value = 1.0
scene.render.film_transparent = False

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode  = 'RGB'
scene.render.resolution_x  = 1080
scene.render.resolution_y  = 1080
scene.render.filepath      = out_dir + 'frame_'
scene.frame_start          = 1
scene.frame_end            = 240

bpy.ops.render.render(animation=True)
print("HEADLESS ANIMATION RENDER COMPLETE")
print("Frames saved to:", out_dir)
