/**
 * useAvatarSpeaker — React hook for the speaking avatar pipeline.
 *
 * const { speak, videoBlob, videoUrl, stage, loading, error, gpuStatus } = useAvatarSpeaker(client)
 */
import { useState, useCallback, useEffect } from 'react'

const STAGES = [
  { pct: 10,  label: 'Sending to GPU server…'          },
  { pct: 22,  label: 'Generating speech (edge-tts)…'   },
  { pct: 38,  label: 'Loading SadTalker model…'         },
  { pct: 55,  label: 'Extracting facial landmarks…'     },
  { pct: 70,  label: 'Rendering lip-sync frames…'       },
  { pct: 85,  label: 'Enhancing with GFPGAN…'           },
  { pct: 95,  label: 'Encoding MP4…'                    },
]

export function useAvatarSpeaker(client) {
  const [loading,    setLoading]    = useState(false)
  const [stage,      setStage]      = useState('')
  const [progress,   setProgress]   = useState(0)
  const [videoBlob,  setVideoBlob]  = useState(null)
  const [videoUrl,   setVideoUrl]   = useState(null)
  const [error,      setError]      = useState(null)
  const [gpuStatus,  setGpuStatus]  = useState('checking') // checking | online | offline
  const [voices,     setVoices]     = useState([])

  // Check GPU on mount
  useEffect(() => {
    client.getGpuHealth().then(h => {
      setGpuStatus(h.status === 'ok' ? 'online' : 'offline')
    })
    client.getVoices('en').then(r => {
      if (r.voices?.length) setVoices(r.voices)
    })
  }, [client])

  const speak = useCallback(async (imageFile, text, opts = {}) => {
    if (!imageFile || !text.trim()) return
    setLoading(true)
    setError(null)
    setVideoBlob(null)
    setVideoUrl(null)
    setProgress(0)

    // Animate fake progress while GPU renders
    let idx = 0
    const interval = setInterval(() => {
      if (idx < STAGES.length) {
        const s = STAGES[idx++]
        setStage(s.label)
        setProgress(s.pct)
      }
    }, 3500)

    try {
      const blob = await client.generateSpeakingAvatar(imageFile, text, opts)
      clearInterval(interval)
      setProgress(100)
      setStage('Done!')
      setVideoBlob(blob)
      setVideoUrl(URL.createObjectURL(blob))
    } catch (e) {
      clearInterval(interval)
      setError(e.message)
      setStage('')
    } finally {
      setLoading(false)
    }
  }, [client])

  const reset = useCallback(() => {
    if (videoUrl) URL.revokeObjectURL(videoUrl)
    setLoading(false)
    setStage('')
    setProgress(0)
    setVideoBlob(null)
    setVideoUrl(null)
    setError(null)
  }, [videoUrl])

  const download = useCallback((filename = 'avatar.mp4') => {
    if (!videoBlob) return
    const a = document.createElement('a')
    a.href     = URL.createObjectURL(videoBlob)
    a.download = filename
    a.click()
  }, [videoBlob])

  return { speak, reset, download, loading, stage, progress, videoBlob, videoUrl, error, gpuStatus, voices }
}
