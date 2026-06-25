"""
Stage 2 – Modern animation rig
  • Blade assembly  (frames 1-60):  each blade rises + snaps into place
  • Logo slow-spin  (frames 60-240): gentle continuous Y rotation
  • Camera push-in + orbit arc
  • Text reveal from below (frames 55-90)
  • 240-frame loop at 24 fps = 10 seconds
"""
import bpy
import math

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end   = 240
scene.render.fps  = 24

# ── Easing helper ─────────────────────────────────────────────────────────────
def ease_out_back(t, overshoot=1.70158):
    t -= 1
    return t * t * ((overshoot + 1) * t + overshoot) + 1

def set_kf(obj, data_path, frame):
    obj.keyframe_insert(data_path=data_path, frame=frame)

def set_interpolation(obj, data_path, interp='BEZIER', easing='EASE_OUT'):
    action = obj.animation_data.action
    if not action:
        return
    for fc in action.fcurves:
        if data_path in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                kp.easing        = easing

# ── Empty as logo pivot ────────────────────────────────────────────────────
pivot = bpy.data.objects.get('LogoPivot')
if not pivot:
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0.16))
    pivot = bpy.context.active_object
    pivot.name = 'LogoPivot'

# Parent blade + base objects to pivot (skip if already parented)
for name in ['Blade_Navy', 'Blade_Gold', 'Blade_Blue', 'BasePlatform']:
    obj = bpy.data.objects.get(name)
    if obj and obj.parent != pivot:
        obj.parent = pivot
        obj.matrix_parent_inverse = pivot.matrix_world.inverted()

# ── ANIMATION 1: Blade assembly ───────────────────────────────────────────
# Each blade starts 5 units below and scales from 0, then snaps up
delays = {'Blade_Navy': 1, 'Blade_Gold': 12, 'Blade_Blue': 24}

for blade_name, delay in delays.items():
    obj = bpy.data.objects.get(blade_name)
    if not obj:
        continue

    final_z = obj.location.z          # preserve the z-offset set earlier
    arrive  = 42 + delay              # frame it arrives
    settle  = arrive + 10             # frame it settles

    # Frame 1 (before delay): invisible below
    scene.frame_set(1)
    obj.location.z = final_z - 5.0
    obj.scale      = (0.0, 0.0, 0.0)
    set_kf(obj, 'location', 1)
    set_kf(obj, 'scale',    1)

    # Arrive frame: slight overshoot
    scene.frame_set(arrive)
    obj.location.z = final_z + 0.18
    obj.scale      = (1.04, 1.04, 1.04)
    set_kf(obj, 'location', arrive)
    set_kf(obj, 'scale',    arrive)

    # Settle frame: final position
    scene.frame_set(settle)
    obj.location.z = final_z
    obj.scale      = (1.0, 1.0, 1.0)
    set_kf(obj, 'location', settle)
    set_kf(obj, 'scale',    settle)

# ── ANIMATION 2: Logo continuous slow spin (pivot Z rotation) ─────────────
scene.frame_set(60)
pivot.rotation_euler = (0, 0, 0)
set_kf(pivot, 'rotation_euler', 60)

scene.frame_set(240)
pivot.rotation_euler = (0, 0, math.radians(120))   # 120° in 180 frames = slow
set_kf(pivot, 'rotation_euler', 240)

# Smooth interpolation on pivot spin
if pivot.animation_data and pivot.animation_data.action:
    for fc in pivot.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'   # constant speed spin

# ── ANIMATION 3: Camera push-in + gentle arc ─────────────────────────────
cam = scene.camera
# Remove any existing animation on camera
if cam.animation_data:
    cam.animation_data_clear()

cam.data.type = 'ORTHO'
cam.data.ortho_scale = 8.5

# Add track-to constraint so camera always faces origin
if 'TrackTo' not in [c.name for c in cam.constraints]:
    track = cam.constraints.new('TRACK_TO')
    track.name      = 'TrackTo'
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis    = 'UP_Y'
    # target = empty at world origin
    tgt = bpy.data.objects.get('CamTarget')
    if not tgt:
        bpy.ops.object.empty_add(location=(0, 0, 0.15))
        tgt = bpy.context.active_object
        tgt.name = 'CamTarget'
    track.target = tgt

# Keyframe camera: start pulled far → push in → slow orbit arc
keyframes_cam = [
    # (frame,  x,    y,    z,   ortho_scale)
    (1,        0.0,  0.0,  14.0,  11.0),   # wide, far
    (55,       0.0,  0.0,  11.5,   8.2),   # pushed in
    (120,      1.5, -0.8,  11.0,   8.0),   # slight side drift
    (180,     -1.0,  0.5,  11.0,   8.0),
    (240,      0.5, -0.3,  11.5,   8.2),   # drift back
]

for frame, x, y, z, scale in keyframes_cam:
    scene.frame_set(frame)
    cam.location          = (x, y, z)
    cam.data.ortho_scale  = scale
    cam.keyframe_insert('location',          frame=frame)
    cam.data.keyframe_insert('ortho_scale',  frame=frame)

# Smooth camera easing
if cam.animation_data and cam.animation_data.action:
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.easing        = 'EASE_IN_OUT'

# ── ANIMATION 4: Text reveal (slide up from below) ────────────────────────
text_kfs = [
    ('Text_TrigunAI',       55, 88),   # (name, start_frame, end_frame)
    ('Text_Innovations',    65, 95),
]

for tname, f_start, f_end in text_kfs:
    obj = bpy.data.objects.get(tname)
    if not obj:
        continue
    final_loc = obj.location.copy()

    scene.frame_set(f_start)
    obj.location.z = final_loc.z - 1.8
    obj.keyframe_insert('location', frame=f_start)

    scene.frame_set(f_end)
    obj.location.z = final_loc.z
    obj.keyframe_insert('location', frame=f_end)

    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BACK'
                kp.easing        = 'EASE_OUT'

# ── ANIMATION 5: Base platform scale-in ──────────────────────────────────
base = bpy.data.objects.get('BasePlatform')
if base:
    scene.frame_set(1)
    base.scale = (0, 0, 0)
    base.keyframe_insert('scale', frame=1)
    scene.frame_set(35)
    base.scale = (1.05, 1.05, 1.05)
    base.keyframe_insert('scale', frame=35)
    scene.frame_set(50)
    base.scale = (1.0, 1.0, 1.0)
    base.keyframe_insert('scale', frame=50)

scene.frame_set(1)
print(f"Animation rig complete – {scene.frame_end} frames at {scene.render.fps} fps")
