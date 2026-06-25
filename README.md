# Blender-Antigravity

**VR cinematography and physics simulation pipeline** — Blender Python scripts for antigravity motion design, audio-reactive 3D scenes, USD asset export, and Meta Quest VR delivery.

Powers the visual identity and VR experiences for [TrigunAI Innovations](https://trigunai.com) and sister app [GuruLok](https://github.com/absolutedimension/ShaderStudio) on Meta Horizon Store.

---

## What's In Here

### 1. Sacred Forest VR Environment
Full VR scene for Meta Quest — sacred geometry, temples, trees, dynamic lighting.

```
SacredForestSetup.cs              # Unity scene assembly
SacredForestEnvironmentController.cs
SacredForestLifeController.cs
SacredForestTemplesSetup.cs
Gurulok_Sacred_Spaces.blend       # Master Blender file (excluded from git — large)
```

### 2. TrigunAI Logo & Brand Animation
Headless Blender rendering pipeline for animated logo exports (GIF, WebM, SVG).

```
trigun_logo.py          # Logo mesh builder
trigun_logo_v2.py       # V2 with premium shaders
trigun_anim_headless.py # Headless render (CI-friendly)
EXPORTS/
  svg_gif/              # Animated SVG + GIF
  web/                  # Web-ready assets
  3d/                   # OBJ + MTL for Three.js
```

### 3. Avatar Animation & Lip Sync
Blender Python scripts for rigging, bone animation, and shape key (blendshape) generation.

```
animate_idle_fixed.py       # Idle breathing animation
animate_hands.py            # Hand gestures
lip_sync.py                 # Shape key lip sync from phoneme data
generate_lip_sync_data.py   # JSON lip sync data generator
inspect_shape_keys.py       # Debug blendshapes
animation_rig.py            # Full rig setup
```

### 4. VR Scene Builder
Programmatic scene construction + GLB export for Meta Quest.

```
vr_scene_builder.py         # Full scene assembly
vr_scene_to_glb.py          # GLB export pipeline
bake_gurulok_vr.py          # Texture baking for VR
bake_vr_export.py           # Optimized VR export
build_gurulok_sacred.py     # Sacred Forest scene builder
```

### 5. TrigunAI SDK
Reusable JavaScript SDK for embedding 3D logo + avatar speaker in web apps.

```
trigunai-sdk/
  src/
    brand/           # Brand config + theme
    components/
      Logo3DPanel.jsx       # Three.js logo viewer
      AvatarSpeakerPanel.jsx # Talking avatar panel
    hooks/
      useLogo3D.js
      useAvatarSpeaker.js
```

---

## Stack

| Layer | Tech |
|-------|------|
| 3D authoring | Blender 4.x (Python API `bpy`) |
| VR runtime | Meta Spatial SDK · Unity |
| Asset format | GLB · USD (Pixar) · FBX |
| Shaders | HLSL (Meta Quest VR-stable) |
| Web viewer | Three.js · React Three Fiber |
| Headless render | Blender CLI (`--background`) |

---

## Running Scripts

All scripts run inside Blender's Python environment:

```bash
# Headless logo render
blender --background --python trigun_anim_headless.py

# Export sacred forest to GLB
blender --background Gurulok_Sacred_Spaces.blend --python vr_scene_to_glb.py

# Generate lip sync data from audio
python generate_lip_sync_data.py --audio input.wav --output lip_sync_data.json
```

For the web viewer:
```bash
cd webapp
pip install -r backend/requirements.txt
python backend/server.py   # Blender job server

cd frontend && open index.html
```

---

## Asset Notes

Large binary files (`.blend`, `.glb`, `.fbx`, `.mp4`) are excluded from git. Store in cloud storage (Azure Blob, S3) or Git LFS. See `.gitignore` for the full exclusion list.

---

## Related Projects

| Repo | Connection |
|------|-----------|
| [ShaderStudio](https://github.com/absolutedimension/ShaderStudio) | Uses exported shaders + audio-reactive visuals |
| [ReactFiberAvatarTalk](https://github.com/absolutedimension/ReactFiberAvatarTalk) | Uses avatar GLBs + lip sync data from this pipeline |
| [NvidiaSimSetup](https://github.com/absolutedimension/NvidiaSimSetup) | USD asset pipeline shared with Isaac Lab |

---

## Author

**Deepak Kumar** — Founder-CTO, TrigunAI Innovations · NVIDIA Inception Member  
[github.com/absolutedimension](https://github.com/absolutedimension) · dkrai.action@gmail.com
