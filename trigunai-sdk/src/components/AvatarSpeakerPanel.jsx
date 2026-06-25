/**
 * AvatarSpeakerPanel — Drop-in React component for the speaking avatar feature.
 * Styled to match TrigunAI Studio's dark theme.
 *
 * Usage:
 *   import { AvatarSpeakerPanel } from '@trigunai/studio-sdk'
 *   <AvatarSpeakerPanel client={client} />
 */
import React, { useRef, useState } from 'react'
import { useAvatarSpeaker } from '../hooks/useAvatarSpeaker.js'
import { PILLARS, COPY } from '../brand/index.js'

const DEFAULT_VOICES = [
  { short:'en-US-AriaNeural',    name:'Aria — US Female (Natural)' },
  { short:'en-US-GuyNeural',     name:'Guy — US Male' },
  { short:'en-US-JennyNeural',   name:'Jenny — US Female' },
  { short:'en-GB-SoniaNeural',   name:'Sonia — UK Female' },
  { short:'en-GB-RyanNeural',    name:'Ryan — UK Male' },
  { short:'en-AU-NatashaNeural', name:'Natasha — AU Female' },
  { short:'en-IN-NeerjaNeural',  name:'Neerja — IN Female' },
]

export function AvatarSpeakerPanel({ client, style = {} }) {
  const fileRef   = useRef(null)
  const videoRef  = useRef(null)

  const [faceFile,   setFaceFile]   = useState(null)
  const [faceSrc,    setFaceSrc]    = useState(null)
  const [text,       setText]       = useState('')
  const [voice,      setVoice]      = useState('en-US-AriaNeural')
  const [rate,       setRate]       = useState(0)
  const [enhancer,   setEnhancer]   = useState('gfpgan')

  const { speak, reset, download, loading, stage, progress, videoUrl, error, gpuStatus } = useAvatarSpeaker(client)

  const selectFace = (f) => {
    if (!f) return
    setFaceFile(f)
    setFaceSrc(URL.createObjectURL(f))
  }

  const handleGenerate = () => {
    if (!faceFile || !text.trim()) return
    const rateStr = (rate >= 0 ? '+' : '') + rate + '%'
    speak(faceFile, text, { voice, rate: rateStr, enhancer })
  }

  const gpuColor = gpuStatus === 'online' ? '#40f090' : gpuStatus === 'checking' ? '#f0c040' : '#f04040'
  const gpuLabel = gpuStatus === 'online' ? COPY.avatar.gpuOnline
                 : gpuStatus === 'checking' ? COPY.avatar.gpuChecking : COPY.avatar.gpuOffline

  return (
    <div style={{ display:'flex', height:'100%', background:'#0a0a12', color:'#cde4ff', fontFamily:'inherit', ...style }}>

      {/* ── Left: Video / Preview area ── */}
      <div style={{ flex:1, position:'relative', overflow:'hidden', background:'radial-gradient(ellipse at 50% 40%,#0d0520,#010214)' }}>

        {/* Idle state */}
        {!videoUrl && !loading && (
          <div style={S.centerMsg}>
            <div style={{ fontSize:48, opacity:.15, marginBottom:12 }}>{PILLARS.TAMAS.icon}</div>
            <div style={{ fontSize:13, color:'rgba(180,200,230,.45)', letterSpacing:.5 }}>
              {COPY.avatar.emptyState}
            </div>
          </div>
        )}

        {/* Loading */}
        {loading && (
          <div style={S.centerMsg}>
            <div style={S.ring} />
            <div style={{ fontSize:13, color:'rgba(180,200,230,.65)', marginTop:4, letterSpacing:.5 }}>{stage}</div>
            <div style={{ width:220, height:3, background:'rgba(124,58,237,.15)', borderRadius:2, overflow:'hidden', marginTop:8 }}>
              <div style={{ height:'100%', width:`${progress}%`, background:'linear-gradient(90deg,#7c3aed,#a855f7)', borderRadius:2, transition:'width .8s ease' }} />
            </div>
            <div style={{ fontSize:11, color:'rgba(180,200,230,.35)', marginTop:6 }}>{progress}% complete</div>
          </div>
        )}

        {/* Video result */}
        {videoUrl && (
          <div style={{ display:'flex', flexDirection:'column', alignItems:'center', justifyContent:'center', height:'100%', gap:16 }}>
            <video ref={videoRef} src={videoUrl} controls autoPlay loop
              style={{ maxWidth:'90%', maxHeight:'78vh', borderRadius:16,
                boxShadow:'0 0 60px rgba(124,58,237,.4)', border:'1px solid rgba(124,58,237,.3)' }} />
            <div style={{ display:'flex', gap:10 }}>
              <button onClick={() => download('speaking_avatar.mp4')} style={S.vidBtn}>{COPY.avatar.downloadBtn}</button>
              <button onClick={reset} style={{ ...S.vidBtn, ...S.vidBtnPrimary }}>{COPY.avatar.newBtn}</button>
            </div>
          </div>
        )}

        {/* GPU status dot */}
        <div style={{ position:'absolute', bottom:12, left:12, display:'flex', alignItems:'center', gap:6, fontSize:10, color:'rgba(180,200,230,.45)' }}>
          <span style={{ width:6, height:6, borderRadius:'50%', background:gpuColor, boxShadow:`0 0 6px ${gpuColor}`, display:'inline-block' }} />
          {gpuLabel}
        </div>
      </div>

      {/* ── Right: Controls sidebar ── */}
      <div style={S.sidebar}>
        <div style={S.sideTitle}>{PILLARS.TAMAS.label}</div>
        <div style={{ fontSize:10, color:'rgba(180,200,230,.25)', marginTop:-6, marginBottom:2, letterSpacing:.5 }}>{PILLARS.TAMAS.meaning}</div>

        {/* Face upload */}
        <div style={S.label}>{COPY.avatar.uploadLabel}</div>
        <div style={S.dropZone}
          onClick={() => fileRef.current?.click()}
          onDragOver={e=>{e.preventDefault();e.currentTarget.style.borderColor='#7c3aed'}}
          onDragLeave={e=>{e.currentTarget.style.borderColor='rgba(124,58,237,.28)'}}
          onDrop={e=>{e.preventDefault();selectFace(e.dataTransfer.files[0])}}>
          {faceSrc
            ? <img src={faceSrc} alt="face" style={{ width:'100%', maxHeight:120, objectFit:'cover', borderRadius:8 }} />
            : <>
                <div style={{ fontSize:28, opacity:.35, marginBottom:6 }}>{PILLARS.TAMAS.icon}</div>
                <div style={{ fontSize:11, color:'rgba(180,200,230,.45)', lineHeight:1.5, textAlign:'center' }}>
                  {COPY.avatar.uploadHint}<br/><span style={{ color:'#a855f7' }}>{COPY.avatar.uploadCta}</span>
                </div>
              </>
          }
        </div>
        <input ref={fileRef} type="file" accept="image/*" style={{ display:'none' }}
          onChange={e=>selectFace(e.target.files[0])} />

        {/* Text */}
        <div style={S.label}>{COPY.avatar.textLabel}</div>
        <textarea value={text} onChange={e=>setText(e.target.value)} rows={4}
          placeholder={COPY.avatar.textHint}
          style={{ width:'100%', background:'rgba(124,58,237,.06)', border:'1px solid rgba(124,58,237,.25)',
            borderRadius:8, color:'#cde4ff', fontSize:12, padding:'9px 10px', resize:'vertical',
            lineHeight:1.6, fontFamily:'inherit', outline:'none', boxSizing:'border-box' }} />

        {/* Voice */}
        <div style={S.label}>{COPY.avatar.voiceLabel}</div>
        <select value={voice} onChange={e=>setVoice(e.target.value)}
          style={{ width:'100%', background:'#0d0d18', border:'1px solid rgba(124,58,237,.25)',
            borderRadius:8, color:'#cde4ff', fontSize:12, padding:'8px', outline:'none' }}>
          {DEFAULT_VOICES.map(v => <option key={v.short} value={v.short}>{v.name}</option>)}
        </select>

        {/* Speed */}
        <div style={S.label}>{COPY.avatar.speedLabel}</div>
        <div style={{ display:'flex', alignItems:'center', gap:8 }}>
          <input type="range" min={-50} max={50} step={5} value={rate}
            onChange={e=>setRate(+e.target.value)}
            style={{ flex:1, accentColor:'#7c3aed', height:3 }} />
          <span style={{ fontSize:11, color:'rgba(180,200,230,.5)', width:36, textAlign:'right' }}>
            {rate>0?'+':''}{rate}%
          </span>
        </div>

        {/* Quality */}
        <div style={S.label}>{COPY.avatar.qualityLabel}</div>
        <select value={enhancer} onChange={e=>setEnhancer(e.target.value)}
          style={{ width:'100%', background:'#0d0d18', border:'1px solid rgba(124,58,237,.25)',
            borderRadius:8, color:'#cde4ff', fontSize:12, padding:'8px', outline:'none' }}>
          <option value="gfpgan">GFPGAN — HD Face Enhancement</option>
          <option value="">None — Fast Mode</option>
        </select>

        {/* Generate */}
        <button onClick={handleGenerate} disabled={!faceFile || !text.trim() || loading}
          style={{ ...S.primaryBtn, background:'linear-gradient(135deg,#7c3aed,#4f1d96)',
            boxShadow:'0 4px 16px rgba(124,58,237,.35)', marginTop:4 }}>
          {loading ? `${stage || COPY.avatar.generating}` : COPY.avatar.generateCta}
        </button>

        {error && (
          <div style={{ fontSize:11, color:'#f04040', background:'rgba(240,64,64,.08)',
            border:'1px solid rgba(240,64,64,.2)', borderRadius:8, padding:'8px 10px' }}>
            {error}
          </div>
        )}

        {/* Info */}
        <div style={{ fontSize:10, color:'rgba(180,200,230,.3)', lineHeight:1.6, marginTop:'auto', paddingTop:8 }}>
          {COPY.avatar.poweredBy}
        </div>
      </div>
    </div>
  )
}

const S = {
  centerMsg: {
    position:'absolute', inset:0, display:'flex', flexDirection:'column',
    alignItems:'center', justifyContent:'center', gap:12, padding:32,
  },
  ring: {
    width:60, height:60, border:'3px solid rgba(124,58,237,.2)', borderTopColor:'#7c3aed',
    borderRadius:'50%', animation:'spin 1.2s linear infinite',
  },
  vidBtn: {
    padding:'8px 20px', borderRadius:20, fontSize:12, fontWeight:600,
    cursor:'pointer', border:'1px solid rgba(124,58,237,.35)', background:'rgba(1,4,22,.7)',
    color:'#c4b5fd', transition:'all .2s',
  },
  vidBtnPrimary: { background:'rgba(124,58,237,.25)', borderColor:'#7c3aed' },
  sidebar: {
    width:240, background:'#0d0d18', borderLeft:'1px solid rgba(124,58,237,.15)',
    padding:'16px 14px', display:'flex', flexDirection:'column', gap:10,
    overflowY:'auto', flexShrink:0,
  },
  sideTitle: { fontSize:11, letterSpacing:2, color:'rgba(180,200,230,.4)', marginBottom:4 },
  label: { fontSize:10, letterSpacing:1.8, color:'rgba(180,200,230,.4)', marginTop:4 },
  dropZone: {
    border:'2px dashed rgba(124,58,237,.28)', borderRadius:10, padding:'16px 12px',
    textAlign:'center', cursor:'pointer', transition:'all .2s', minHeight:80,
    display:'flex', flexDirection:'column', alignItems:'center', justifyContent:'center',
  },
  primaryBtn: {
    padding:'11px', border:'none', borderRadius:10, color:'#fff',
    fontSize:13, fontWeight:700, cursor:'pointer', transition:'all .2s',
  },
}
