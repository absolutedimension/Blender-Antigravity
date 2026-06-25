/**
 * useLogo3D — React hook for the 3D logo generation pipeline.
 *
 * const { generate, status, glbUrl, params, loading, error } = useLogo3D(client)
 */
import { useState, useCallback, useRef } from 'react'

export function useLogo3D(client) {
  const [status,  setStatus]  = useState('idle')   // idle | uploading | analyzing | scripting | rendering | done | error
  const [message, setMessage] = useState('')
  const [glbUrl,  setGlbUrl]  = useState(null)
  const [params,  setParams]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)
  const [logs,    setLogs]    = useState([])
  const wsRef = useRef(null)

  const addLog = (stage, msg) =>
    setLogs(prev => [...prev, { stage, msg, ts: Date.now() }])

  const generate = useCallback(async (imageFile) => {
    setLoading(true)
    setError(null)
    setGlbUrl(null)
    setParams(null)
    setLogs([])
    setStatus('uploading')

    try {
      addLog('info', 'Uploading logo…')
      const { job_id } = await client.uploadLogo(imageFile)

      // Open WebSocket for progress
      const ws = new WebSocket(client.wsUrl(job_id))
      wsRef.current = ws

      ws.onmessage = (e) => {
        const d = JSON.parse(e.data)
        if (d.stage === 'ping') return

        setStatus(d.stage)
        setMessage(d.msg || '')
        addLog(d.stage, d.msg || '')

        if (d.params) setParams(d.params)

        if (d.stage === 'done' && d.glb_url) {
          setGlbUrl(`${client.baseUrl}${d.glb_url}`)
          setLoading(false)
          ws.close()
        }
        if (d.stage === 'error') {
          setError(d.msg)
          setLoading(false)
          ws.close()
        }
      }

      ws.onerror = () => {
        setError('WebSocket connection failed')
        setLoading(false)
      }
    } catch (e) {
      setError(e.message)
      setLoading(false)
      setStatus('error')
      addLog('error', e.message)
    }
  }, [client])

  const loadDemo = useCallback(() => {
    setGlbUrl(client.demoModelUrl())
    setStatus('done')
    setLoading(false)
    addLog('done', 'Loaded TrigunAI demo model')
  }, [client])

  const reset = useCallback(() => {
    wsRef.current?.close()
    setStatus('idle')
    setMessage('')
    setGlbUrl(null)
    setParams(null)
    setLogs([])
    setError(null)
    setLoading(false)
  }, [])

  return { generate, loadDemo, reset, status, message, glbUrl, params, loading, error, logs }
}
