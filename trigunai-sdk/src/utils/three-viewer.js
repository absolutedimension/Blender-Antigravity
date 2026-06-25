/**
 * ThreeViewer — imperative Three.js + GLSL viewer.
 * Mounts into any DOM canvas element.
 * Called by the Logo3DViewer React component.
 */
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { GLTFLoader }    from 'three/addons/loaders/GLTFLoader.js'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass }     from 'three/addons/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'
import { ShaderPass }     from 'three/addons/postprocessing/ShaderPass.js'
import { OutputPass }     from 'three/addons/postprocessing/OutputPass.js'

// ── Chroma + Vignette post-pass ────────────────────────────────────────────────
const ChromaShader = {
  uniforms: { tDiffuse: { value: null }, uAberr: { value: 0.004 }, uVig: { value: 1.0 }, uTime: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uAberr,uVig,uTime; varying vec2 vUv;
    void main(){
      vec2 d=vUv-.5; vec2 off=normalize(d)*length(d)*uAberr;
      vec3 c=vec3(texture2D(tDiffuse,vUv+off).r,texture2D(tDiffuse,vUv).g,texture2D(tDiffuse,vUv-off*.8).b);
      float v=1.-dot(d,d)*3.*uVig; c*=clamp(v,0.,1.);
      float n=fract(sin(dot(vUv*999.,vec2(12.98,78.23))+uTime*.1)*43758.5);
      c+=(n-.5)*.010; gl_FragColor=vec4(c,1.);
    }`,
}

// ── Fresnel PBR material ────────────────────────────────────────────────────────
function fresnelMat(base, rim, metallic, roughness, emit) {
  return new THREE.ShaderMaterial({
    uniforms: {
      uBase:  { value: new THREE.Color(...base) },
      uRim:   { value: new THREE.Color(...rim)  },
      uMetal: { value: metallic  },
      uRough: { value: roughness },
      uEmit:  { value: emit      },
      uTime:  { value: 0         },
      uLight: { value: new THREE.Vector3(.6,1.,.8).normalize() },
    },
    vertexShader: `
      varying vec3 vN,vV;
      void main(){ vec4 wp=modelMatrix*vec4(position,1.); vN=normalize(normalMatrix*normal);
        vV=normalize(cameraPosition-wp.xyz); gl_Position=projectionMatrix*viewMatrix*wp; }`,
    fragmentShader: `
      uniform vec3 uBase,uRim,uLight; uniform float uMetal,uRough,uEmit,uTime;
      varying vec3 vN,vV;
      float D(float nh,float r){ float a=r*r*r*r; float d=nh*nh*(a-1.)+1.; return a/(3.14159*d*d); }
      vec3 F(float c,vec3 f0){ return f0+(1.-f0)*pow(1.-c,5.); }
      void main(){
        vec3 N=normalize(vN),V=normalize(vV),L=normalize(uLight),H=normalize(L+V);
        float NL=max(dot(N,L),0.),NV=max(dot(N,V),.001),NH=max(dot(N,H),0.),HV=max(dot(H,V),0.);
        vec3 f0=mix(vec3(.04),uBase,uMetal),Fv=F(HV,f0);
        vec3 spec=Fv*D(NH,max(uRough,.04))/(4.*NV*NL+.001)*NL;
        vec3 diff=(1.-Fv)*(1.-uMetal)*uBase/3.14159*NL;
        float facing=pow(1.-NV,3.); float pulse=.75+.25*sin(uTime*2.1);
        vec3 rim=uRim*facing*uEmit*pulse;
        vec3 iri=vec3(.5+.5*sin(NV*6.28+uTime*.6),.5+.5*sin(NV*6.28+uTime*.6+2.094),.5+.5*sin(NV*6.28+uTime*.6+4.189))*.07*uMetal;
        vec3 col=uBase*.07+diff+spec*2.5+rim+iri; col=col/(col+.6); col=pow(col,vec3(1./2.2));
        gl_FragColor=vec4(col,1.);
      }`,
    side: THREE.DoubleSide,
  })
}

const CAM_PRESETS = {
  iso:      [new THREE.Vector3(4.5, 3.5, 5.5),  new THREE.Vector3(0, .3, 0)],
  front:    [new THREE.Vector3(0,   .5,  9.0),   new THREE.Vector3(0, .3, 0)],
  side:     [new THREE.Vector3(9.0, .5,  0),     new THREE.Vector3(0, .3, 0)],
  top:      [new THREE.Vector3(0,   10., .001),  new THREE.Vector3(0, 0,  0)],
  low:      [new THREE.Vector3(-3.5,-2., 7.0),   new THREE.Vector3(0, .3, 0)],
}

export class ThreeViewer {
  constructor(canvas, opts = {}) {
    this.canvas   = canvas
    this.opts     = { bloom: 1.2, rim: 2.5, aberr: 0.004, vignette: true, ...opts }
    this.model    = null
    this.mixer    = null
    this._tweenT  = 1
    this._tFrom   = {}
    this._tTo     = {}
    this._raf     = null
    this._init()
  }

  _init() {
    const { canvas } = this
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
    this.renderer.shadowMap.enabled = true
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping
    this.renderer.toneMappingExposure = 1.2
    this.renderer.outputColorSpace = THREE.SRGBColorSpace

    this.scene = new THREE.Scene()
    this.scene.background = new THREE.Color(0x010214)
    this.scene.fog = new THREE.FogExp2(0x010214, 0.035)

    this.camera = new THREE.PerspectiveCamera(42, 1, .1, 200)
    this.camera.position.copy(CAM_PRESETS.iso[0])

    this.controls = new OrbitControls(this.camera, canvas)
    this.controls.enableDamping = true
    this.controls.dampingFactor = 0.07
    this.controls.target.copy(CAM_PRESETS.iso[1])
    this.controls.update()

    // Lights
    this.scene.add(new THREE.AmbientLight(0x0c1e50, 1.0))
    const key = new THREE.DirectionalLight(0xf0f4ff, 4.0)
    key.position.set(4, 6, 5); key.castShadow = true
    this.scene.add(key)
    const fill = new THREE.DirectionalLight(0x1a40ff, 1.4)
    fill.position.set(-5, 2, -3)
    this.scene.add(fill)
    const rim = new THREE.DirectionalLight(0xd19a0a, 1.0)
    rim.position.set(0, -3, -6)
    this.scene.add(rim)

    // Ground
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(30, 30),
      new THREE.MeshStandardMaterial({ color: 0x010820, metalness: .7, roughness: .5 })
    )
    ground.rotation.x = -Math.PI / 2; ground.position.y = -3; ground.receiveShadow = true
    this.scene.add(ground)

    // Particles
    const pg = new THREE.BufferGeometry()
    const pp = new Float32Array(900); for (let i = 0; i < 900; i++) pp[i] = (Math.random()-.5)*40
    pg.setAttribute('position', new THREE.BufferAttribute(pp, 3))
    this.scene.add(new THREE.Points(pg, new THREE.PointsMaterial({ color: 0x1a4080, size: .05, transparent: true, opacity: .4 })))

    // Post processing
    this.composer = new EffectComposer(this.renderer)
    this.composer.addPass(new RenderPass(this.scene, this.camera))
    this.bloomPass = new UnrealBloomPass(new THREE.Vector2(800, 600), this.opts.bloom, .5, .68)
    this.composer.addPass(this.bloomPass)
    this.chromaPass = new ShaderPass(ChromaShader)
    this.composer.addPass(this.chromaPass)
    this.composer.addPass(new OutputPass())

    this.clock = new THREE.Clock()
    this._loop()
  }

  _loop() {
    this._raf = requestAnimationFrame(() => this._loop())
    const dt = this.clock.getDelta()
    const t  = this.clock.elapsedTime

    this._stepTween(dt)
    this.controls.update()
    if (this.mixer) this.mixer.update(dt)

    this.chromaPass.uniforms.uTime.value  = t
    this.chromaPass.uniforms.uAberr.value = this.opts.aberr
    this.chromaPass.uniforms.uVig.value   = this.opts.vignette ? 1 : 0
    this.bloomPass.strength = this.opts.bloom

    this.scene.traverse(o => {
      if (o.isMesh && o.material?.uniforms?.uTime) {
        o.material.uniforms.uTime.value = t
        o.material.uniforms.uEmit.value = this.opts.rim
      }
    })
    this.composer.render()
  }

  // Camera tween
  setView(name) {
    const [pos, tgt] = CAM_PRESETS[name] || CAM_PRESETS.iso
    const cp = this.camera.position, ct = this.controls.target
    this._tFrom = { px:cp.x, py:cp.y, pz:cp.z, tx:ct.x, ty:ct.y, tz:ct.z }
    this._tTo   = { px:pos.x, py:pos.y, pz:pos.z, tx:tgt.x, ty:tgt.y, tz:tgt.z }
    this._tweenT = 0
  }

  _stepTween(dt) {
    if (this._tweenT >= 1) return
    this._tweenT = Math.min(this._tweenT + dt * 1.6, 1)
    const e = this._tweenT < .5 ? 2*this._tweenT*this._tweenT : -1+(4-2*this._tweenT)*this._tweenT
    const lerp = (a, b) => a + (b - a) * e
    this.camera.position.set(lerp(this._tFrom.px, this._tTo.px), lerp(this._tFrom.py, this._tTo.py), lerp(this._tFrom.pz, this._tTo.pz))
    this.controls.target.set(lerp(this._tFrom.tx, this._tTo.tx), lerp(this._tFrom.ty, this._tTo.ty), lerp(this._tFrom.tz, this._tTo.tz))
    this.controls.update()
  }

  loadGLB(url, params = null) {
    if (this.model) { this.scene.remove(this.model); this.model = null }
    if (this.mixer) { this.mixer.stopAllAction(); this.mixer = null }

    const c = params?.colors || {}
    const navy = c.primary   || [.02,.07,.42]
    const blue = c.secondary || [.04,.46,.90]
    const gold = c.accent    || [.82,.60,.03]
    const r    = params?.roughness || .10
    const m    = params?.metallic  || .90
    const e    = params?.emit_strength || 2.5
    const mats = {
      navy: fresnelMat(navy, blue.map(v=>Math.min(v*2.5,1)), m,    r,    e),
      blue: fresnelMat(blue, blue.map(v=>Math.min(v*1.8,1)), m*.85,r*1.1,e*.9),
      gold: fresnelMat(gold, gold.map(v=>Math.min(v*1.4,1)), .96,  .07,  e*.8),
    }

    new GLTFLoader().load(url, (gltf) => {
      const model = gltf.scene
      model.traverse(o => {
        if (!o.isMesh) return
        o.castShadow = o.receiveShadow = true
        const n = o.name.toLowerCase()
        if      (n.includes('navy') || n.includes('primary'))   o.material = mats.navy
        else if (n.includes('blue') || n.includes('secondary')) o.material = mats.blue
        else if (n.includes('gold') || n.includes('accent'))    o.material = mats.gold
      })
      const box   = new THREE.Box3().setFromObject(model)
      const size  = box.getSize(new THREE.Vector3())
      const scale = 4.5 / Math.max(size.x, size.y, size.z)
      model.scale.setScalar(scale)
      model.position.sub(box.getCenter(new THREE.Vector3()).multiplyScalar(scale))
      model.position.y += .3

      if (gltf.animations?.length) {
        this.mixer = new THREE.AnimationMixer(model)
        gltf.animations.forEach(c => this.mixer.clipAction(c).play())
      }
      this.scene.add(model)
      this.model = model
      this.setView('iso')
    })
  }

  resize(w, h) {
    this.camera.aspect = w / h
    this.camera.updateProjectionMatrix()
    this.renderer.setSize(w, h)
    this.composer.setSize(w, h)
    this.bloomPass.resolution.set(w, h)
  }

  set(key, val) { this.opts[key] = val }

  destroy() {
    cancelAnimationFrame(this._raf)
    this.renderer.dispose()
  }
}
