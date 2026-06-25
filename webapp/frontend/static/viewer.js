/**
 * Logo3D — Three.js viewer with GLSL post-processing + view presets
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ── State ─────────────────────────────────────────────────────────────────────
const state = {
  bloom: 1.2, rim: 2.5, speed: 0.3,
  aberr: 0.005, vignette: true, wire: false,
  autoRotate: false,
  jobId: null, ws: null, selectedFile: null,
  model: null, mixer: null,
  camTween: null, // active camera tween
  frameCount: 0, lastFpsTime: 0,
  activeView: 'iso',
};

// ── Camera presets ────────────────────────────────────────────────────────────
const CAM_PRESETS = {
  iso:      { pos: new THREE.Vector3( 4.5,  3.5,  5.5), target: new THREE.Vector3(0, 0.3, 0) },
  front:    { pos: new THREE.Vector3( 0,    0.5,  9.0), target: new THREE.Vector3(0, 0.3, 0) },
  side:     { pos: new THREE.Vector3( 9.0,  0.5,  0  ), target: new THREE.Vector3(0, 0.3, 0) },
  top:      { pos: new THREE.Vector3( 0,   10.0,  0.001), target: new THREE.Vector3(0, 0, 0) },
  bottom45: { pos: new THREE.Vector3(-3.5, -2.0,  7.0), target: new THREE.Vector3(0, 0.3, 0) },
};

// ── GLSL: Chroma + Vignette post pass ─────────────────────────────────────────
const ChromaVignetteShader = {
  uniforms: {
    tDiffuse:  { value: null },
    uAberr:    { value: 0.005 },
    uVignette: { value: 1.0 },
    uTime:     { value: 0.0 },
  },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }
  `,
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse;
    uniform float uAberr;
    uniform float uVignette;
    uniform float uTime;
    varying vec2 vUv;

    vec3 sampleAberr(sampler2D tex, vec2 uv, float s) {
      vec2 dir = uv - 0.5;
      vec2 off = normalize(dir) * length(dir) * s;
      return vec3(
        texture2D(tex, uv + off).r,
        texture2D(tex, uv      ).g,
        texture2D(tex, uv - off * 0.8).b
      );
    }

    void main() {
      vec3 col = sampleAberr(tDiffuse, vUv, uAberr);
      // Vignette
      vec2 d = vUv - 0.5;
      float vig = 1.0 - dot(d, d) * 3.0 * uVignette;
      col *= clamp(vig, 0.0, 1.0);
      // Film grain
      float noise = fract(sin(dot(vUv * 1000.0, vec2(12.9898,78.233)) + uTime * 0.1) * 43758.5453);
      col += (noise - 0.5) * 0.010;
      gl_FragColor = vec4(col, 1.0);
    }
  `,
};

// ── GLSL: Fresnel PBR material ────────────────────────────────────────────────
function makeFresnelMaterial(base, rim, metallic, roughness, emitStr) {
  return new THREE.ShaderMaterial({
    uniforms: {
      uBase:    { value: new THREE.Color(base[0], base[1], base[2]) },
      uRim:     { value: new THREE.Color(rim[0],  rim[1],  rim[2])  },
      uMetal:   { value: metallic  },
      uRough:   { value: roughness },
      uEmit:    { value: emitStr   },
      uTime:    { value: 0.0       },
      uLight:   { value: new THREE.Vector3(0.6, 1.0, 0.8).normalize() },
    },
    vertexShader: /* glsl */`
      varying vec3 vN; varying vec3 vV; varying vec3 vWP;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWP = wp.xyz;
        vN  = normalize(normalMatrix * normal);
        vV  = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */`
      uniform vec3  uBase, uRim, uLight;
      uniform float uMetal, uRough, uEmit, uTime;
      varying vec3 vN, vV, vWP;

      float D_GGX(float NH, float r) {
        float a2 = r*r*r*r;
        float d  = NH*NH*(a2-1.0)+1.0;
        return a2/(3.14159*d*d);
      }
      vec3 F_Schlick(float c, vec3 F0) { return F0+(1.0-F0)*pow(1.0-c,5.0); }

      void main() {
        vec3 N = normalize(vN);
        vec3 V = normalize(vV);
        vec3 L = normalize(uLight);
        vec3 H = normalize(L+V);
        float NL = max(dot(N,L),0.0);
        float NV = max(dot(N,V),0.001);
        float NH = max(dot(N,H),0.0);
        float HV = max(dot(H,V),0.0);

        vec3 F0 = mix(vec3(0.04), uBase, uMetal);
        vec3 F  = F_Schlick(HV, F0);
        vec3 spec = F * D_GGX(NH, max(uRough,0.04)) / (4.0*NV*NL+0.001) * NL;
        vec3 diff = (1.0-F) * (1.0-uMetal) * uBase / 3.14159 * NL;
        vec3 amb  = uBase * 0.07;

        // Animated rim glow
        float facing = pow(1.0 - NV, 3.0);
        float pulse   = 0.75 + 0.25 * sin(uTime * 2.1);
        vec3  rim     = uRim * facing * uEmit * pulse;

        // Iridescent thin-film shift
        vec3 iri = vec3(
          0.5+0.5*sin(NV*6.28+uTime*0.6),
          0.5+0.5*sin(NV*6.28+uTime*0.6+2.094),
          0.5+0.5*sin(NV*6.28+uTime*0.6+4.189)
        ) * 0.07 * uMetal;

        vec3 col = amb + diff + spec*2.5 + rim + iri;
        // ACES tone map
        col = col/(col+0.6);
        col = pow(col, vec3(1.0/2.2));
        gl_FragColor = vec4(col, 1.0);
      }
    `,
    side: THREE.DoubleSide,
  });
}

// ── Three.js Setup ─────────────────────────────────────────────────────────────
const canvas    = document.getElementById('canvas3d');
const overlay   = document.getElementById('viewport-overlay');
const loadRing  = document.getElementById('loading-ring');
const statusEl  = document.getElementById('viewport-status');
const orbitHint = document.getElementById('orbit-hint');
const hudFps    = document.getElementById('hud-fps');
const hudTri    = document.getElementById('hud-tri');
const hudView   = document.getElementById('hud-view');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x010214);
scene.fog = new THREE.FogExp2(0x010214, 0.035);

// Start camera at iso preset
const preset0 = CAM_PRESETS.iso;
const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 200);
camera.position.copy(preset0.pos);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping  = true;
controls.dampingFactor  = 0.07;
controls.autoRotate     = false;
controls.autoRotateSpeed = 1.2;
controls.minDistance    = 2;
controls.maxDistance    = 25;
controls.target.copy(preset0.target);
controls.update();

// Post-processing
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(800, 600), state.bloom, 0.5, 0.68
);
composer.addPass(bloomPass);

const chromaPass = new ShaderPass(ChromaVignetteShader);
composer.addPass(chromaPass);
composer.addPass(new OutputPass());

// Lighting
scene.add(new THREE.AmbientLight(0x0c1e50, 1.0));

const keyLight = new THREE.DirectionalLight(0xf0f4ff, 4.0);
keyLight.position.set(4, 6, 5);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.camera.near = 0.5;
keyLight.shadow.camera.far  = 30;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x1a40ff, 1.4);
fillLight.position.set(-5, 2, -3);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xd19a0a, 1.0);
rimLight.position.set(0, -3, -6);
scene.add(rimLight);

const topLight = new THREE.DirectionalLight(0xffffff, 0.8);
topLight.position.set(0, 8, 0);
scene.add(topLight);

// Ground
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(30, 30),
  new THREE.MeshStandardMaterial({ color: 0x010820, metalness: 0.7, roughness: 0.5 })
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -3.0;
ground.receiveShadow = true;
scene.add(ground);

// Particles
(() => {
  const geo = new THREE.BufferGeometry();
  const N = 1000;
  const pos = new Float32Array(N * 3);
  for (let i = 0; i < N * 3; i++) pos[i] = (Math.random() - 0.5) * 40;
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  scene.add(new THREE.Points(geo,
    new THREE.PointsMaterial({ color: 0x1a4080, size: 0.05, transparent: true, opacity: 0.45 })
  ));
})();

// ── Resize ─────────────────────────────────────────────────────────────────────
function onResize() {
  const vp = document.getElementById('viewport');
  const w  = vp.clientWidth, h = vp.clientHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  composer.setSize(w, h);
  bloomPass.resolution.set(w, h);
}
window.addEventListener('resize', onResize);
onResize();

// ── Camera tween (smooth view transition) ─────────────────────────────────────
const _tweenFrom = { px:0, py:0, pz:0, tx:0, ty:0, tz:0 };
const _tweenTo   = { px:0, py:0, pz:0, tx:0, ty:0, tz:0 };
let _tweenT = 1.0; // 0→1, 1 = done

function startCamTween(toPos, toTarget) {
  _tweenFrom.px = camera.position.x; _tweenFrom.py = camera.position.y; _tweenFrom.pz = camera.position.z;
  _tweenFrom.tx = controls.target.x; _tweenFrom.ty = controls.target.y; _tweenFrom.tz = controls.target.z;
  _tweenTo.px = toPos.x;    _tweenTo.py = toPos.y;    _tweenTo.pz = toPos.z;
  _tweenTo.tx = toTarget.x; _tweenTo.ty = toTarget.y; _tweenTo.tz = toTarget.z;
  _tweenT = 0.0;
}

function easeInOut(t) { return t < 0.5 ? 2*t*t : -1+(4-2*t)*t; }

function updateCamTween(dt) {
  if (_tweenT >= 1.0) return;
  _tweenT = Math.min(_tweenT + dt * 1.6, 1.0); // ~0.6s duration
  const e = easeInOut(_tweenT);
  camera.position.set(
    _tweenFrom.px + (_tweenTo.px - _tweenFrom.px) * e,
    _tweenFrom.py + (_tweenTo.py - _tweenFrom.py) * e,
    _tweenFrom.pz + (_tweenTo.pz - _tweenFrom.pz) * e,
  );
  controls.target.set(
    _tweenFrom.tx + (_tweenTo.tx - _tweenFrom.tx) * e,
    _tweenFrom.ty + (_tweenTo.ty - _tweenFrom.ty) * e,
    _tweenFrom.tz + (_tweenTo.tz - _tweenFrom.tz) * e,
  );
  controls.update();
}

// ── setView (exposed globally) ────────────────────────────────────────────────
window.setView = function(name) {
  const p = CAM_PRESETS[name];
  if (!p) return;
  startCamTween(p.pos, p.target);
  state.activeView = name;
  hudView.textContent = name + ' view';

  // Update active button
  document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById('vbtn-' + name);
  if (btn) btn.classList.add('active');
};

// ── Auto-rotate toggle ─────────────────────────────────────────────────────────
window.toggleAutoRotate = function() {
  state.autoRotate = !state.autoRotate;
  controls.autoRotate = state.autoRotate;
  const btn = document.getElementById('autorotate-btn');
  btn.classList.toggle('active', state.autoRotate);
};

// ── Clock + render loop ────────────────────────────────────────────────────────
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const dt = clock.getDelta();
  const t  = clock.elapsedTime;

  updateCamTween(dt);
  controls.update();

  if (state.mixer) state.mixer.update(dt);

  // Update shader uniforms
  chromaPass.uniforms.uTime.value    = t;
  chromaPass.uniforms.uAberr.value   = state.aberr;
  chromaPass.uniforms.uVignette.value = state.vignette ? 1.0 : 0.0;
  bloomPass.strength = state.bloom;

  scene.traverse(obj => {
    if (obj.isMesh && obj.material?.uniforms?.uTime) {
      obj.material.uniforms.uTime.value = t;
      obj.material.uniforms.uEmit.value = state.rim;
    }
  });

  // FPS
  state.frameCount++;
  if (t - state.lastFpsTime >= 1.0) {
    hudFps.textContent = state.frameCount + ' fps';
    state.frameCount = 0;
    state.lastFpsTime = t;
  }

  composer.render();
}
animate();

// Set default active button
document.getElementById('vbtn-iso')?.classList.add('active');
hudView.textContent = 'iso view';

// ── Load GLB ──────────────────────────────────────────────────────────────────
const loader = new GLTFLoader();

function buildMatMap(params) {
  const c = params?.colors || {};
  const navy = c.primary   || [0.02, 0.07, 0.42];
  const blue = c.secondary || [0.04, 0.46, 0.90];
  const gold = c.accent    || [0.82, 0.60, 0.03];
  const r = params?.roughness    || 0.10;
  const m = params?.metallic     || 0.90;
  const e = params?.emit_strength || 2.5;
  const clamp = (v, max=1) => Math.min(v * max, 1.0);
  return {
    navy: makeFresnelMaterial(navy, blue.map(v=>clamp(v,2.5)), m,     r,    e),
    blue: makeFresnelMaterial(blue, blue.map(v=>clamp(v,1.8)), m*.85, r*1.1, e*.9),
    gold: makeFresnelMaterial(gold, gold.map(v=>clamp(v,1.4)), 0.96,  0.07,  e*.8),
    text: makeFresnelMaterial(navy, blue.map(v=>clamp(v,2.0)), 0.82,  0.09,  e*.7),
  };
}

function loadGLB(url, params = null) {
  if (state.model) { scene.remove(state.model); state.model = null; }
  if (state.mixer)  { state.mixer.stopAllAction(); state.mixer = null; }

  setLoading(true, 'Loading 3D model…');

  loader.load(url, (gltf) => {
    const model = gltf.scene;
    const matMap = buildMatMap(params);
    let triCount = 0;

    model.traverse(obj => {
      if (!obj.isMesh) return;
      obj.castShadow = obj.receiveShadow = true;
      triCount += (obj.geometry.index
        ? obj.geometry.index.count / 3
        : obj.geometry.attributes.position.count / 3);

      const n = obj.name.toLowerCase();
      let mat = null;
      if      (n.includes('navy') || n.includes('primary'))              mat = matMap.navy;
      else if (n.includes('blue') || n.includes('secondary'))            mat = matMap.blue;
      else if (n.includes('gold') || n.includes('accent'))               mat = matMap.gold;
      else if (n.includes('text') || n.includes('brand') || n.includes('trigun')) mat = matMap.text;

      if (mat && !state.wire) obj.material = mat;
      if (state.wire && obj.material) obj.material.wireframe = true;
    });

    // Center + scale to fit
    const box   = new THREE.Box3().setFromObject(model);
    const size  = box.getSize(new THREE.Vector3());
    const scale = 4.5 / Math.max(size.x, size.y, size.z);
    model.scale.setScalar(scale);
    const center = box.getCenter(new THREE.Vector3()).multiplyScalar(scale);
    model.position.sub(center);
    model.position.y += 0.3; // lift slightly above ground

    // Animations
    if (gltf.animations?.length) {
      state.mixer = new THREE.AnimationMixer(model);
      gltf.animations.forEach(clip => state.mixer.clipAction(clip).play());
    }

    scene.add(model);
    state.model = model;

    hudTri.textContent = Math.round(triCount).toLocaleString() + ' tri';
    setLoading(false, '');

    // Flash orbit hint
    orbitHint.style.opacity = '1';
    setTimeout(() => { orbitHint.style.opacity = '0'; }, 3500);

    // Jump to iso view on load
    setView('iso');

  }, (prog) => {
    if (prog.total) setLoading(true, `Loading… ${Math.round(prog.loaded/prog.total*100)}%`);
  }, (err) => {
    console.error(err);
    setLoading(false, 'Failed to load model');
  });
}

function setLoading(show, msg) {
  loadRing.style.display = show ? 'block' : 'none';
  statusEl.textContent   = msg;
  overlay.style.display  = (show || msg) ? 'flex' : 'none';
}

// ── File upload ────────────────────────────────────────────────────────────────
const fileInput  = document.getElementById('file-input');
const dropZone   = document.getElementById('drop-zone');
const previewImg = document.getElementById('preview-img');
const genBtn     = document.getElementById('gen-btn');
const spinner    = document.getElementById('spinner');

fileInput.addEventListener('change', e => { if (e.target.files[0]) selectFile(e.target.files[0]); });
dropZone.addEventListener('dragover',  e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault(); dropZone.classList.remove('drag-over');
  if (e.dataTransfer.files[0]) selectFile(e.dataTransfer.files[0]);
});

function selectFile(f) {
  state.selectedFile = f;
  previewImg.style.display = 'block';
  previewImg.src = URL.createObjectURL(f);
  genBtn.disabled = false;
  log('info', `Selected: ${f.name} (${(f.size/1024).toFixed(1)} KB)`);
}

// ── Generate ──────────────────────────────────────────────────────────────────
window.generate = async function() {
  if (!state.selectedFile) return;
  genBtn.disabled = true;
  spinner.style.display = 'block';

  const form = new FormData();
  form.append('file', state.selectedFile);
  log('info', 'Uploading image…');

  try {
    const res  = await fetch('/upload', { method: 'POST', body: form });
    const data = await res.json();
    state.jobId = data.job_id;
    connectWS(data.job_id);
  } catch(e) {
    log('error', `Upload failed: ${e.message}`);
    genBtn.disabled = false;
    spinner.style.display = 'none';
  }
};

window.loadDemo = function() {
  log('info', 'Loading TrigunAI demo model…');
  loadGLB('/model/default', null);
};

function connectWS(jobId) {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  const ws = new WebSocket(`${proto}://${location.host}/ws/${jobId}`);
  state.ws = ws;

  ws.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.stage === 'ping') return;
    log(d.stage, d.msg);
    if (d.params) showParams(d.params);
    if (d.stage === 'done' && d.glb_url) {
      genBtn.disabled = false; spinner.style.display = 'none';
      loadGLB(d.glb_url, d.params);
      ws.close();
    }
    if (d.stage === 'error') {
      genBtn.disabled = false; spinner.style.display = 'none';
      ws.close();
    }
  };
  ws.onerror = () => { log('error', 'Connection error'); genBtn.disabled = false; spinner.style.display = 'none'; };
}

// ── Shader control callbacks ───────────────────────────────────────────────────
window.updateShader = function(key, val) { state[key] = parseFloat(val); };
window.toggleFX = function(key) {
  state[key] = !state[key];
  const btn = document.getElementById(`toggle-${key}`);
  btn?.classList.toggle('active', state[key]);
  if (btn) btn.textContent = state[key] ? 'On' : 'Off';
  if (key === 'wire') {
    scene.traverse(obj => { if (obj.isMesh && obj.material) obj.material.wireframe = state.wire; });
  }
};

// ── UI helpers ─────────────────────────────────────────────────────────────────
const logEl = document.getElementById('log');
function log(stage, msg) {
  const entry = document.createElement('div');
  entry.className = 'log-entry';
  entry.innerHTML = `<div class="log-dot ${stage}"></div><span>${msg}</span>`;
  logEl.appendChild(entry);
  logEl.scrollTop = logEl.scrollHeight;
}

function showParams(p) {
  const card = document.getElementById('params-card');
  const body = document.getElementById('params-body');
  card.style.display = 'block';
  const c = p.colors || {};
  const hex = rgb => rgb?.length >= 3
    ? '#' + rgb.map(v => Math.round(v*255).toString(16).padStart(2,'0')).join('')
    : '#???';
  body.innerHTML = `
    <div class="param-row"><span class="param-key">Brand</span><span class="param-val">${p.brand_name||'—'}</span></div>
    <div class="param-row"><span class="param-key">Tagline</span><span class="param-val">${p.tagline||'—'}</span></div>
    <div class="param-row"><span class="param-key">Shape</span><span class="param-val">${p.shape_type||'—'}</span></div>
    <div class="param-row"><span class="param-key">Primary</span><span class="param-val" style="color:${hex(c.primary)}">${hex(c.primary)}</span></div>
    <div class="param-row"><span class="param-key">Secondary</span><span class="param-val" style="color:${hex(c.secondary)}">${hex(c.secondary)}</span></div>
    <div class="param-row"><span class="param-key">Accent</span><span class="param-val" style="color:${hex(c.accent)}">${hex(c.accent)}</span></div>
    <div class="param-row"><span class="param-key">Metallic</span><span class="param-val">${((p.metallic||0)*100).toFixed(0)}%</span></div>
    <div class="param-row"><span class="param-key">Roughness</span><span class="param-val">${(p.roughness||0).toFixed(2)}</span></div>
  `;
}

// Init
setLoading(false, '');
overlay.style.display = 'flex';
statusEl.textContent  = 'Load the TrigunAI demo or upload your logo';
