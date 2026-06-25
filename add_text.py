import bpy
import math

# ─── Helper: create a 3D text object ─────────────────────────────────────────
def make_text(name, body, location, scale, extrude=0.08,
              r=1.0, g=1.0, b=1.0, metallic=0.7, roughness=0.2,
              align='CENTER'):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.active_object
    obj.name = name

    tf = obj.data
    tf.body          = body
    tf.align_x       = align
    tf.align_y       = 'CENTER'
    tf.size          = 1.0
    tf.extrude       = extrude
    tf.bevel_depth   = 0.012
    tf.bevel_resolution = 3

    # Use a clean bold-looking built-in font (Blender default)
    # For 'AI' we'll set it in the same object with a color override via material slots

    obj.scale = scale

    mat = bpy.data.materials.new(name + '_mat')
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value   = (r, g, b, 1.0)
    bsdf.inputs['Metallic'].default_value     = metallic
    bsdf.inputs['Roughness'].default_value    = roughness
    bsdf.inputs['Specular IOR Level'].default_value = 1.0
    obj.data.materials.append(mat)

    return obj

# ─── "Trigun" — dark navy ──────────────────────────────────────────────────
trigun = make_text(
    name      = 'Text_Trigun',
    body      = 'Trigun',
    location  = (-0.62, -2.55, 0.04),
    scale     = (0.52, 0.52, 0.52),
    extrude   = 0.07,
    r=0.02, g=0.07, b=0.38,
    metallic=0.75, roughness=0.18
)

# ─── "AI" — light cyan/blue ────────────────────────────────────────────────
ai_text = make_text(
    name      = 'Text_AI',
    body      = 'AI',
    location  = (0.90, -2.55, 0.04),
    scale     = (0.52, 0.52, 0.52),
    extrude   = 0.07,
    r=0.05, g=0.50, b=0.90,
    metallic=0.55, roughness=0.18
)

# ─── "— INNOVATIONS —" — gold, smaller, spaced ────────────────────────────
innov = make_text(
    name      = 'Text_Innovations',
    body      = '—  I N N O V A T I O N S  —',
    location  = (0.0, -3.20, 0.04),
    scale     = (0.22, 0.22, 0.22),
    extrude   = 0.05,
    r=0.82, g=0.62, b=0.04,
    metallic=0.88, roughness=0.12
)

print("Text objects added: Trigun, AI, INNOVATIONS")
