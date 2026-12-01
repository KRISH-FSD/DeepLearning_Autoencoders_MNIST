import { useEffect, useState } from 'react'
import { studioService } from '../services/studioService'

export function useHealthStatus() {
  const [status, setStatus] = useState({
    loading: true,
    ready: false,
    modelName: 'Auto_digit_encoder.h5',
    error: null,
  })

  useEffect(() => {
    const controller = new AbortController()
    let active = true

    async function check() {
      try {
        const res = await studioService.getHealthReady(controller.signal)
        if (!active) return
        setStatus({
          loading: false,
          ready: Boolean(res?.model_loaded && res?.warmup_completed),
          modelName: res?.model_name || 'Auto_digit_encoder.h5',
          modelVersion: res?.model_version || null,
          error: null,
        })
      } catch (err) {
        if (!active || err?.name === 'AbortError') return
        setStatus({
          loading: false,
          ready: false,
          modelName: 'Auto_digit_encoder.h5',
          error: err?.message || 'Backend unavailable',
        })
      }
    }

    check()
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  return status
}
