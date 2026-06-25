"""
Generate SVG logo + animated GIF from existing renders.
Run: python3 generate_svg_gif.py
"""
import os, math, subprocess, sys

BASE = '/Users/deepakkumarrai/Documents/Blender-Antigravity/EXPORTS'
SRC  = '/Users/deepakkumarrai/Documents/Blender-Antigravity'

# ── 1. SVG LOGO ───────────────────────────────────────────────────────────────
def pt(angle, r, cx=200, cy=200):
    return (cx + r*math.cos(angle), cy - r*math.sin(angle))

def arc(cx, cy, r, a_start, a_end, n=60):
    pts = []
    for i in range(n+1):
        t = i/n
        a = a_start + t*(a_end - a_start)
        pts.append((cx + r*math.cos(a), cy - r*math.sin(a)))
    return pts

def pts_to_d(pts, close=True):
    d = f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"
    for x, y in pts[1:]:
        d += f" L {x:.2f},{y:.2f}"
    if close: d += " Z"
    return d

# Triangle triskelion blade in SVG
def blade_path(start_a, cx=200, cy=195, outer_R=140, inner_r=40, n=60):
    a0   = start_a
    a60  = start_a + math.pi/3
    a120 = start_a + 2*math.pi/3

    def tri_r(angle):
        a_rel = (angle - math.pi/2) % (2*math.pi/3) - math.pi/3
        return outer_R * math.cos(math.pi/6) / max(math.cos(a_rel), 0.001)

    pts = []
    # Outer arc along triangle boundary
    for i in range(n):
        t = i/(n-1)
        a = a0 + t*(a120-a0)
        r = tri_r(a)
        pts.append((cx + r*math.cos(a), cy - r*math.sin(a)))

    # Right cap
    ox = cx + tri_r(a120)*math.cos(a120); oy = cy - tri_r(a120)*math.sin(a120)
    ix = cx + inner_r*math.cos(a60);      iy = cy - inner_r*math.sin(a60)
    for i in range(1, 8):
        t = i/8
        bx = ox+t*(ix-ox); by = oy+t*(iy-oy)
        bulge = 4*t*(1-t)*12
        d = math.hypot(bx-cx, by-cy)
        if d: bx += bulge*(bx-cx)/d; by += bulge*(by-cy)/d
        pts.append((bx, by))

    # Inner arc (back)
    for i in range(n):
        t = i/(n-1)
        a = a60 - t*math.pi/3
        pts.append((cx + inner_r*math.cos(a), cy - inner_r*math.sin(a)))

    # Left cap
    ix = cx + inner_r*math.cos(a0); iy = cy - inner_r*math.sin(a0)
    ox = cx + tri_r(a0)*math.cos(a0); oy = cy - tri_r(a0)*math.sin(a0)
    for i in range(1, 8):
        t = i/8
        bx = ix+t*(ox-ix); by = iy+t*(oy-iy)
        bulge = 4*t*(1-t)*8
        d = math.hypot(bx-cx, by-cy)
        if d: bx += bulge*(bx-cx)/d; by += bulge*(by-cy)/d
        pts.append((bx, by))

    return pts_to_d(pts)

# Circuit dot helper
def circle(cx, cy, r):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" />'

# Build SVG
W, H = 400, 520
svg_lines = [
f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <radialGradient id="bg" cx="50%" cy="40%" r="70%">
    <stop offset="0%" stop-color="#0a1535"/>
    <stop offset="100%" stop-color="#020510"/>
  </radialGradient>

  <!-- Blade gradients -->
  <linearGradient id="gNav" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#0d2a7a"/>
    <stop offset="60%" stop-color="#0a1f5e"/>
    <stop offset="100%" stop-color="#061240"/>
  </linearGradient>
  <linearGradient id="gBlu" x1="100%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#1a8fe8"/>
    <stop offset="50%" stop-color="#0d75c5"/>
    <stop offset="100%" stop-color="#0757a0"/>
  </linearGradient>
  <linearGradient id="gGld" x1="0%" y1="100%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#5a4200"/>
    <stop offset="50%" stop-color="#c49a05"/>
    <stop offset="100%" stop-color="#f0c420"/>
  </linearGradient>

  <!-- Rim glow filter -->
  <filter id="rimGlow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="4" result="blur"/>
    <feFlood flood-color="#4488ff" flood-opacity="0.6" result="color"/>
    <feComposite in="color" in2="blur" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="rimGlow2" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="4" result="blur"/>
    <feFlood flood-color="#88ddff" flood-opacity="0.5" result="color"/>
    <feComposite in="color" in2="blur" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="rimGlow3" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="4" result="blur"/>
    <feFlood flood-color="#ffd700" flood-opacity="0.5" result="color"/>
    <feComposite in="color" in2="blur" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="textGlow">
    <feGaussianBlur in="SourceAlpha" stdDeviation="3" result="blur"/>
    <feFlood flood-color="#2255ff" flood-opacity="0.7" result="color"/>
    <feComposite in="color" in2="blur" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="goldGlow">
    <feGaussianBlur in="SourceAlpha" stdDeviation="3" result="blur"/>
    <feFlood flood-color="#c49a05" flood-opacity="0.7" result="color"/>
    <feComposite in="color" in2="blur" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>

  <!-- Animated spin for logo group -->
  <style>
    .logo-group {{ transform-origin: 200px 195px; animation: spin 8s linear infinite; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    .circuit-dot {{ animation: pulse 2s ease-in-out infinite; }}
    .circuit-dot.d1 {{ animation-delay: 0s; }}
    .circuit-dot.d2 {{ animation-delay: 0.66s; }}
    .circuit-dot.d3 {{ animation-delay: 1.33s; }}
    @keyframes pulse {{
      0%,100% {{ opacity:0.4; r:3; }}
      50%  {{ opacity:1.0; r:5; }}
    }}
    .text-trigun {{ animation: fadeUp 1s ease-out 0.5s both; }}
    .text-innov  {{ animation: fadeUp 1s ease-out 0.8s both; }}
    @keyframes fadeUp {{
      from {{ opacity:0; transform: translateY(20px); }}
      to   {{ opacity:1; transform: translateY(0); }}
    }}
  </style>
</defs>

<!-- Background -->
<rect width="{W}" height="{H}" fill="url(#bg)"/>

<!-- Dark circle base -->
<circle cx="200" cy="195" r="158" fill="#07101f" opacity="0.85"/>
''']

# Three blades
blade_cfg = [
    (math.radians(90),  'url(#gNav)', 'rimGlow'),
    (math.radians(210), 'url(#gGld)', 'rimGlow3'),
    (math.radians(330), 'url(#gBlu)', 'rimGlow2'),
]

svg_lines.append('<g class="logo-group">')
for angle, fill, filt in blade_cfg:
    d = blade_path(angle)
    svg_lines.append(f'  <path d="{d}" fill="{fill}" filter="url(#{filt})" opacity="0.95"/>')

# Circuit dots — navy blade area
nav_dots = [(-38, -88), (-58, -60), (-22, -65), (-50, -108), (-72, -78)]
for dx, dy in nav_dots:
    svg_lines.append(f'  <circle class="circuit-dot d1" cx="{200+dx}" cy="{195+dy}" r="3.5" fill="#55aaff" opacity="0.9"/>')
nav_lines = [((-38,-88),(-58,-60)),((-58,-60),(-22,-65)),((-50,-108),(-38,-88)),((-72,-78),(-58,-60))]
for (ax,ay),(bx,by) in nav_lines:
    svg_lines.append(f'  <line x1="{200+ax}" y1="{195+ay}" x2="{200+bx}" y2="{195+by}" stroke="#55aaff" stroke-width="1.2" opacity="0.7"/>')

# Gold blade dots
gld_dots = [(-12, 55), (22, 68), (-38, 45), (5, 48), (-50, 62)]
for dx, dy in gld_dots:
    svg_lines.append(f'  <circle class="circuit-dot d2" cx="{200+dx}" cy="{195+dy}" r="3.5" fill="#ffd700" opacity="0.9"/>')
gld_lines = [((-12,55),(22,68)),((-38,45),(-12,55)),((5,48),(22,68)),((-50,62),(-38,45))]
for (ax,ay),(bx,by) in gld_lines:
    svg_lines.append(f'  <line x1="{200+ax}" y1="{195+ay}" x2="{200+bx}" y2="{195+by}" stroke="#ffd700" stroke-width="1.2" opacity="0.7"/>')

# Blue blade dots
blu_dots = [(55, -42), (72, -18), (40, -18), (82, -38), (60, 8)]
for dx, dy in blu_dots:
    svg_lines.append(f'  <circle class="circuit-dot d3" cx="{200+dx}" cy="{195+dy}" r="3.5" fill="#88eeff" opacity="0.9"/>')
blu_lines = [((55,-42),(72,-18)),((55,-42),(40,-18)),((82,-38),(72,-18)),((72,-18),(60,8))]
for (ax,ay),(bx,by) in blu_lines:
    svg_lines.append(f'  <line x1="{200+ax}" y1="{195+ay}" x2="{200+bx}" y2="{195+by}" stroke="#88eeff" stroke-width="1.2" opacity="0.7"/>')

svg_lines.append('</g>')

# Text: TrigunAI
svg_lines.append(f'''
<g class="text-trigun">
  <text x="200" y="385" text-anchor="middle" font-family="Arial,sans-serif"
        font-size="36" font-weight="700" filter="url(#textGlow)">
    <tspan fill="#1a3a99">Trigun</tspan><tspan fill="#1a8fe8">AI</tspan>
  </text>
</g>
<g class="text-innov">
  <text x="200" y="415" text-anchor="middle" font-family="Arial,sans-serif"
        font-size="11" font-weight="600" letter-spacing="4" fill="#c49a05"
        filter="url(#goldGlow)">— INNOVATIONS —</text>
</g>
''')

svg_lines.append('</svg>')

svg_out = os.path.join(BASE, 'svg_gif', 'TrigunAI_logo_animated.svg')
with open(svg_out, 'w') as f:
    f.write('\n'.join(svg_lines))
print(f"SVG written: {svg_out}")

# ── Static SVG (no spin animation) ────────────────────────────────────────────
static_svg = '\n'.join(svg_lines).replace(
    'class="logo-group"', 'class=""'
).replace(
    '.logo-group { transform-origin: 200px 195px; animation: spin 8s linear infinite; }', ''
).replace(
    '@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }', ''
)
static_out = os.path.join(BASE, 'svg_gif', 'TrigunAI_logo_static.svg')
with open(static_out, 'w') as f:
    f.write(static_svg)
print(f"Static SVG written: {static_out}")

# ── 2. ANIMATED GIF from preview PNGs ─────────────────────────────────────────
try:
    from PIL import Image
    frames_src = [
        os.path.join(SRC, 'preview_f0042.png'),
        os.path.join(SRC, 'preview_f0065.png'),
        os.path.join(SRC, 'preview_f0100.png'),
        os.path.join(SRC, 'preview_f0180.png'),
        os.path.join(SRC, 'preview_f0100.png'),  # reverse
        os.path.join(SRC, 'preview_f0065.png'),
    ]
    images = []
    for fp in frames_src:
        if os.path.exists(fp):
            img = Image.open(fp).convert('RGBA')
            img = img.resize((400, 400), Image.LANCZOS)
            # Convert to P mode for GIF
            bg = Image.new('RGBA', img.size, (2, 5, 16, 255))
            combined = Image.alpha_composite(bg, img).convert('RGB')
            images.append(combined)

    if images:
        gif_out = os.path.join(BASE, 'svg_gif', 'TrigunAI_animated.gif')
        images[0].save(
            gif_out,
            save_all=True,
            append_images=images[1:],
            duration=280,       # ms per frame
            loop=0,             # infinite loop
            optimize=True,
        )
        print(f"GIF written: {gif_out}")
    else:
        print("No frames found for GIF")
except ImportError:
    print("Pillow not installed — installing...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'Pillow', '-q'])
    print("Re-run the script after install.")

# ── 3. VIDEO from existing frames via ffmpeg ───────────────────────────────────
# Create a slideshow video from the 5 best PNGs
video_frames_dir = os.path.join(BASE, 'svg_gif', 'tmp_frames')
os.makedirs(video_frames_dir, exist_ok=True)

preview_files = [
    ('preview_f0042.png', 48),   # name, hold_frames
    ('preview_f0065.png', 36),
    ('preview_f0100.png', 60),
    ('preview_f0180.png', 60),
    ('preview_f0100.png', 36),
    ('preview_f0065.png', 24),
]

frame_idx = 0
for fname, hold in preview_files:
    src_path = os.path.join(SRC, fname)
    if not os.path.exists(src_path):
        continue
    for _ in range(hold):
        dst = os.path.join(video_frames_dir, f'f{frame_idx:05d}.png')
        os.symlink(src_path, dst) if not os.path.exists(dst) else None
        frame_idx += 1

video_out = os.path.join(BASE, 'animation', 'TrigunAI_preview.mp4')
result = subprocess.run([
    'ffmpeg', '-y',
    '-framerate', '24',
    '-i', os.path.join(video_frames_dir, 'f%05d.png'),
    '-vf', 'scale=1080:1080,format=yuv420p',
    '-c:v', 'libx264',
    '-crf', '18',
    '-preset', 'slow',
    '-pix_fmt', 'yuv420p',
    video_out
], capture_output=True, text=True)

if result.returncode == 0:
    print(f"Video written: {video_out}")
else:
    print("ffmpeg error:", result.stderr[-300:])

print("\nAll exports done!")
