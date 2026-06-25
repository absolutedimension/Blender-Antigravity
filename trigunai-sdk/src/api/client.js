/**
 * TrigunAI Studio SDK — API Client
 * Talks to the Logo3D FastAPI backend + SadTalker GPU proxy.
 *
 * Usage:
 *   import { TrigunAIClient } from '@trigunai/studio-sdk'
 *   const client = new TrigunAIClient({ baseUrl: 'https://your-backend.trigunai.com' })
 */

export class TrigunAIClient {
  /**
   * @param {object} config
   * @param {string} config.baseUrl   - URL of your Logo3D FastAPI backend
   * @param {number} [config.timeout] - Request timeout ms (default 700000)
   */
  constructor({ baseUrl = '', timeout = 700_000 } = {}) {
    this.baseUrl = baseUrl.replace(/\/$/, '')
    this.timeout = timeout
  }

  // ── Logo3D ──────────────────────────────────────────────────────────────────

  /**
   * Upload a logo image → returns { job_id }
   * Connect to /ws/{job_id} for progress, then GET /model/{job_id} for GLB.
   */
  async uploadLogo(imageFile) {
    const form = new FormData()
    form.append('file', imageFile)
    const res = await fetch(`${this.baseUrl}/upload`, { method: 'POST', body: form })
    if (!res.ok) throw new Error(`Upload failed: ${res.statusText}`)
    return res.json() // { job_id }
  }

  /** WebSocket URL for logo generation progress */
  wsUrl(jobId) {
    const proto = this.baseUrl.startsWith('https') ? 'wss' : 'ws'
    const host  = this.baseUrl.replace(/^https?:\/\//, '')
    return `${proto}://${host}/ws/${jobId}`
  }

  /** URL to fetch the generated GLB file */
  modelUrl(jobId) {
    return `${this.baseUrl}/model/${jobId}`
  }

  /** URL of the pre-built TrigunAI demo model */
  demoModelUrl() {
    return `${this.baseUrl}/model/default`
  }

  // ── Speaking Avatar ─────────────────────────────────────────────────────────

  /**
   * Generate a speaking avatar video.
   * @param {File}   imageFile  - Face photo
   * @param {string} text       - Text for the avatar to speak
   * @param {object} [opts]     - voice, rate, pitch, enhancer, preprocess
   * @returns {Blob}  MP4 video blob
   */
  async generateSpeakingAvatar(imageFile, text, opts = {}) {
    const {
      voice      = 'en-US-AriaNeural',
      rate       = '+0%',
      pitch      = '+0Hz',
      enhancer   = 'gfpgan',
      preprocess = 'crop',
    } = opts

    const form = new FormData()
    form.append('image',      imageFile)
    form.append('text',       text)
    form.append('voice',      voice)
    form.append('rate',       rate)
    form.append('pitch',      pitch)
    form.append('enhancer',   enhancer)
    form.append('still',      'true')
    form.append('preprocess', preprocess)

    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), this.timeout)

    try {
      const res = await fetch(`${this.baseUrl}/lipsync/speak`, {
        method: 'POST',
        body: form,
        signal: controller.signal,
      })
      clearTimeout(timer)
      if (!res.ok) {
        const err = await res.json().catch(() => ({ error: res.statusText }))
        throw new Error(err.error || res.statusText)
      }
      return res.blob() // MP4
    } catch (e) {
      clearTimeout(timer)
      throw e
    }
  }

  /**
   * Upload face photo + audio file → MP4 (when you already have audio)
   */
  async lipSyncWithAudio(imageFile, audioFile, opts = {}) {
    const { enhancer = 'gfpgan', preprocess = 'crop' } = opts
    const form = new FormData()
    form.append('image',      imageFile)
    form.append('audio',      audioFile)
    form.append('enhancer',   enhancer)
    form.append('still',      'true')
    form.append('preprocess', preprocess)

    const res = await fetch(`${this.baseUrl}/lipsync/upload`, { method: 'POST', body: form })
    if (!res.ok) throw new Error(`LipSync failed: ${res.statusText}`)
    return res.blob()
  }

  /** Fetch available TTS voices */
  async getVoices(locale = 'en') {
    const res = await fetch(`${this.baseUrl}/lipsync/voices?locale=${locale}`)
    if (!res.ok) return { voices: [] }
    return res.json()
  }

  /** Check GPU machine status */
  async getGpuHealth() {
    try {
      const res = await fetch(`${this.baseUrl}/lipsync/health`, {
        signal: AbortSignal.timeout(6000),
      })
      return res.json()
    } catch {
      return { status: 'unreachable' }
    }
  }
}
