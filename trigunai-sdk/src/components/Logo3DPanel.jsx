/**
 * Logo3DPanel — Drop-in React component for the 3D logo generator.
 * Styled to match TrigunAI Studio's dark theme exactly.
 *
 * Usage:
 *   import { Logo3DPanel } from '@trigunai/studio-sdk'
 *   import { TrigunAIClient } from '@trigunai/studio-sdk'
 *
 *   const client = new TrigunAIClient({ baseUrl: 'https://api.trigunai.com' })
 *   <Logo3DPanel client={client} />
 */
import React, { useRef, useEffect, useCallback, useState } from 'react'
import { useLogo3D }    from '../hooks/useLogo3D.js'
import { ThreeViewer }  from '../utils/three-viewer.js'
import { PILLARS, COPY } from '../brand/index.js'

const VIEWS = ['iso','front','side','top','low']
const VIEW_LABELS = { iso:'⬡ Iso', front:'▣ Front', side:'◧ Side', top:'⬜ Top', low:'↗ Low' }

export function Logo3DPanel({ client, style = {} }) {
  const canvasRef   = useRef(null)
  const viewerRef   = useRef(null)
  const fileRef     = useRef(null)
  const [activeView, setActiveView]     = useState('iso')
  const [autoRotate, setAutoRotate]     = useState(false)
  const [bloom,      setBloom]          = useState(1.2)
  const [rim,        setRim]            = useState(2.5)
  const [aberr,      setAberr]          = useState(0.004)
  const [previewSrc, setPreviewSrc]     = useState(null)
  const [triCount,   setTriCount]       = useState(null)

  const { generate, loadDemo, status, message, glbUrl, params, loading, error, logs } = useLogo3D(client)

  // Mount Three.js viewer
  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const v = new ThreeViewer(canvas, { bloom, rim, aberr, vignette: true })
    viewerRef.current = v

    const ro = new ResizeObserver(() => {
      const p = canvas.parentElement
      if (p) v.resize(p.clientWidth, p.clientHeight)
    })
    ro.observe(canvas.parentElement)
    v.resize(canvas.parentElement.clientWidth, canvas.parentElement.clientHeight)

    return () => { ro.disconnect(); v.destroy() }
  }, [])

  // Load GLB when ready
  useEffect(() => {
    if (glbUrl && viewerRef.current) {
      viewerRef.current.loadGLB(glbUrl, params)
    }
  }, [glbUrl, params])

  // Sync shader controls
  useEffect(() => { viewerRef.current?.set('bloom', bloom) }, [bloom])
  useEffect(() => { viewerRef.current?.set('rim',   rim)   }, [rim])
  useEffect(() => { viewerRef.current?.set('aberr', aberr) }, [aberr])
  useEffect(() => {
    if (viewerRef.current) viewerRef.current.controls.autoRotate = autoRotate
  }, [autoRotate])

  const handleFile = (f) => {
    if (!f) return
    setPreviewSrc(URL.createObjectURL(f))
    generate(f)
  }

  const onViewBtn = (v) => {
    setActiveView(v)
    viewerRef.current?.setView(v)
  }

  return (
    <div style={{ display:'flex', height:'100%', background:'#0a0a12', color:'#cde4ff', fontFamily:'inherit', ...style }}>

      {/* ── Left: Canvas ── */}
      <div style={{ flex:1, position:'relative', overflow:'hidden' }}>
        <canvas ref={canvasRef} style={{ width:'100%', height:'100%', display:'block' }} />

        {/* Scanlines */}
        <div style={{ position:'absolute', inset:0, background:'repeating-linear-gradient(0deg,transparent,transparent 3px,rgba(0,0,0,.04) 3px,rgba(0,0,0,.04) 4px)', pointerEvents:'none' }} />

        {/* View toolbar */}
        <div style={S.toolbar}>
          {VIEWS.map(v => (
            <button key={v} onClick={() => onViewBtn(v)}
              style={{ ...S.viewBtn, ...(activeView===v ? S.viewBtnActive : {}) }}>
              {VIEW_LABELS[v]}
            </button>
          ))}
        </div>

        {/* Auto-rotate */}
        <button onClick={() => setAutoRotate(p=>!p)} style={{ ...S.cornerBtn, left:12 }}>
          <span style={{ width:6, height:6, borderRadius:'50%', background: autoRotate ? '#0a74e8' : 'rgba(180,200,230,.35)', display:'inline-block', marginRight:6, boxShadow: autoRotate ? '0 0 6px #0a74e8' : 'none' }} />
          Auto-Rotate
        </button>

        {/* Reset */}
        <button onClick={() => onViewBtn('iso')} style={{ ...S.cornerBtn, right:12 }}>
          ↺ Reset
        </button>

        {/* Loading overlay */}
        {loading && (
          <div style={S.overlay}>
            <div style={S.ring} />
            <div style={{ fontSize:13, color:'rgba(180,200,230,.7)', background:'rgba(1,4,22,.6)', padding:'6px 16px', borderRadius:20 }}>
              {message || 'Processing…'}
            </div>
          </div>
        )}

        {/* HUD */}
        <div style={S.hud}>
          {triCount && <div>{triCount} tri</div>}
          <div>{COPY.logo3d.poweredBy}</div>
        </div>
      </div>

      {/* ── Right: Controls sidebar (matches ShaderStudio style) ── */}
      <div style={S.sidebar}>
        <div style={S.sideTitle}>{PILLARS.SATTVA.label}</div>
        <div style={{ fontSize:10, color:'rgba(180,200,230,.25)', marginTop:-6, marginBottom:2, letterSpacing:.5 }}>{PILLARS.SATTVA.meaning}</div>

        {/* Upload */}
        <div style={S.label}>{COPY.logo3d.uploadLabel}</div>
        <div style={S.dropZone} onClick={() => fileRef.current?.click()}
          onDragOver={e=>{e.preventDefault();e.currentTarget.style.borderColor='#0a74e8'}}
          onDragLeave={e=>{e.currentTarget.style.borderColor='rgba(10,116,232,.25)'}}
          onDrop={e=>{e.preventDefault();handleFile(e.dataTransfer.files[0])}}>
          {previewSrc
            ? <img src={previewSrc} alt="preview" style={{ width:'100%', maxHeight:100, objectFit:'contain', borderRadius:6 }} />
            : <>
                <div style={{ fontSize:22, opacity:.4, marginBottom:6 }}>⊕</div>
                <div style={{ fontSize:11, color:'rgba(180,200,230,.5)', lineHeight:1.5 }}>
                  {COPY.logo3d.uploadHint}<br/><span style={{ color:'#0a74e8' }}>{COPY.logo3d.uploadCta}</span>
                </div>
              </>
          }
        </div>
        <input ref={fileRef} type="file" accept="image/*" style={{ display:'none' }}
          onChange={e => handleFile(e.target.files[0])} />

        <button onClick={() => generate(fileRef.current?.files[0])} disabled={!previewSrc || loading}
          style={{ ...S.primaryBtn, marginTop:2 }}>
          {loading ? COPY.logo3d.generating : COPY.logo3d.generateCta}
        </button>

        <button onClick={loadDemo} style={S.secondaryBtn}>
          {COPY.logo3d.demoBtn}
        </button>

        {/* Shader controls */}
        <div style={S.label}>{COPY.shared.shaderControls}</div>

        <div style={S.controlRow}>
          <span style={S.controlLabel}>Bloom</span>
          <input type="range" min={0} max={3} step={0.05} value={bloom}
            onChange={e=>setBloom(+e.target.value)} style={S.slider} />
        </div>
        <div style={S.controlRow}>
          <span style={S.controlLabel}>Rim Glow</span>
          <input type="range" min={0} max={5} step={0.1} value={rim}
            onChange={e=>setRim(+e.target.value)} style={S.slider} />
        </div>
        <div style={S.controlRow}>
          <span style={S.controlLabel}>Aberration</span>
          <input type="range" min={0} max={0.02} step={0.001} value={aberr}
            onChange={e=>setAberr(+e.target.value)} style={S.slider} />
        </div>

        {/* Params */}
        {params && (
          <>
            <div style={S.label}>{COPY.shared.detectedLabel}</div>
            <div style={S.paramsCard}>
              {[
                ['Brand', params.brand_name],
                ['Shape', params.shape_type],
                ['Metallic', `${((params.metallic||0)*100).toFixed(0)}%`],
              ].map(([k,v]) => (
                <div key={k} style={{ display:'flex', justifyContent:'space-between', fontSize:11 }}>
                  <span style={{ color:'rgba(180,200,230,.5)' }}>{k}</span>
                  <span style={{ color:'#cde4ff', fontWeight:600 }}>{v}</span>
                </div>
              ))}
            </div>
          </>
        )}

        {/* Log */}
        {logs.length > 0 && (
          <>
            <div style={S.label}>{COPY.shared.pipelineLabel}</div>
            <div style={S.logBox}>
              {logs.slice(-5).map((l, i) => (
                <div key={i} style={{ display:'flex', gap:6, alignItems:'flex-start', marginBottom:3 }}>
                  <span style={{ width:6, height:6, borderRadius:'50%', marginTop:4, flexShrink:0,
                    background: l.stage==='done'?'#40f090':l.stage==='error'?'#f04040':l.stage==='rendering'?'#f04090':'#40a8f0' }} />
                  <span style={{ fontSize:11, color:'rgba(180,200,230,.65)', lineHeight:1.4 }}>{l.msg}</span>
                </div>
              ))}
            </div>
          </>
        )}

        {error && <div style={{ fontSize:11, color:'#f04040', padding:'8px 0' }}>{error}</div>}
      </div>
    </div>
  )
}

// ── Styles (matches ShaderStudio dark theme) ───────────────────────────────────
const S = {
  toolbar: {
    position:'absolute', top:12, left:'50%', transform:'translateX(-50%)',
    display:'flex', gap:4, background:'rgba(1,4,22,.78)', border:'1px solid rgba(10,116,232,.22)',
    borderRadius:30, padding:'4px 8px', backdropFilter:'blur(10px)', zIndex:5,
  },
  viewBtn: {
    background:'transparent', border:'1px solid transparent', borderRadius:20,
    color:'rgba(180,200,230,.55)', fontSize:11, fontWeight:600, padding:'4px 12px',
    cursor:'pointer', transition:'all .18s', letterSpacing:.8,
  },
  viewBtnActive: {
    background:'rgba(10,116,232,.22)', borderColor:'#0a74e8', color:'#fff',
    boxShadow:'0 0 8px rgba(10,116,232,.3)',
  },
  cornerBtn: {
    position:'absolute', top:12, background:'rgba(1,4,22,.75)', border:'1px solid rgba(10,116,232,.22)',
    borderRadius:8, color:'rgba(180,200,230,.6)', fontSize:11, padding:'5px 12px',
    cursor:'pointer', backdropFilter:'blur(10px)', display:'flex', alignItems:'center',
    transition:'all .18s', zIndex:5,
  },
  overlay: {
    position:'absolute', inset:0, display:'flex', flexDirection:'column',
    alignItems:'center', justifyContent:'center', gap:16, background:'rgba(1,2,20,.6)',
    backdropFilter:'blur(4px)',
  },
  ring: {
    width:56, height:56, border:'3px solid rgba(10,116,232,.2)', borderTopColor:'#0a74e8',
    borderRadius:'50%', animation:'spin 1.2s linear infinite',
  },
  hud: {
    position:'absolute', bottom:12, right:12, fontSize:10, color:'rgba(180,200,230,.5)',
    textAlign:'right', lineHeight:1.7, background:'rgba(1,4,22,.55)', padding:'5px 10px',
    borderRadius:8, border:'1px solid rgba(10,116,232,.1)', pointerEvents:'none',
  },
  sidebar: {
    width:240, background:'#0d0d18', borderLeft:'1px solid rgba(10,116,232,.15)',
    padding:'16px 14px', display:'flex', flexDirection:'column', gap:10,
    overflowY:'auto', flexShrink:0,
  },
  sideTitle: { fontSize:11, letterSpacing:2, color:'rgba(180,200,230,.4)', marginBottom:4 },
  label: { fontSize:10, letterSpacing:1.8, color:'rgba(180,200,230,.4)', marginTop:4 },
  dropZone: {
    border:'2px dashed rgba(10,116,232,.28)', borderRadius:10, padding:'18px 12px',
    textAlign:'center', cursor:'pointer', transition:'all .2s', minHeight:80,
    display:'flex', flexDirection:'column', alignItems:'center', justifyContent:'center',
  },
  primaryBtn: {
    padding:'11px', background:'linear-gradient(135deg,#0a74e8,#0644a8)', border:'none',
    borderRadius:10, color:'#fff', fontSize:13, fontWeight:700, cursor:'pointer',
    boxShadow:'0 4px 16px rgba(10,116,232,.35)', transition:'all .2s',
  },
  secondaryBtn: {
    padding:'9px', background:'transparent', border:'1px solid rgba(10,116,232,.25)',
    borderRadius:10, color:'rgba(180,200,230,.55)', fontSize:12, cursor:'pointer',
    transition:'all .2s',
  },
  controlRow: { display:'flex', alignItems:'center', gap:8 },
  controlLabel: { fontSize:11, color:'rgba(180,200,230,.5)', width:68, flexShrink:0 },
  slider: { flex:1, height:3, cursor:'pointer', accentColor:'#0a74e8' },
  paramsCard: {
    background:'rgba(10,116,232,.06)', border:'1px solid rgba(10,116,232,.18)',
    borderRadius:8, padding:'10px', display:'flex', flexDirection:'column', gap:4,
  },
  logBox: { display:'flex', flexDirection:'column', maxHeight:120, overflowY:'auto' },
}
