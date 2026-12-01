import { useCallback, useEffect, useRef, useState } from 'react'
import { studioService } from '../services/studioService'
import { useActiveInput } from './useActiveInput'

export function buildInputFormData(inputSource, noiseConfig, extra = {}) {
  const fd = new FormData()

  if (inputSource.mode === 'sample' && inputSource.sampleId) {
    fd.append('sample_id', inputSource.sampleId)
  } else if (inputSource.mode === 'upload' && inputSource.file) {
    fd.append('file', inputSource.file)
  } else if (inputSource.mode === 'canvas' && inputSource.canvasBlob) {
    fd.append('file', inputSource.canvasBlob, 'canvas_digit.png')
  } else {
    return null
  }

  if (inputSource.invert !== null && inputSource.invert !== undefined) {
    fd.append('invert', String(inputSource.invert))
  }

  if (extra.includeNoiseEnabled) {
    fd.append('noise_enabled', String(noiseConfig.enabled))
  }
  fd.append('noise_type', noiseConfig.enabled ? noiseConfig.noiseType : 'none')
  fd.append('intensity', String(noiseConfig.enabled ? noiseConfig.intensity : 0))
  if (noiseConfig.seed !== null && noiseConfig.seed !== undefined) {
    fd.append('seed', String(noiseConfig.seed))
  }

  Object.entries(extra).forEach(([k, v]) => {
    if (k !== 'includeNoiseEnabled' && v !== null && v !== undefined) {
      fd.append(k, String(v))
    }
  })

  return fd
}

export function useRestorationStudio() {
  const { inputSource, noiseConfig, setNoiseConfig, lastResult, setLastResult } = useActiveInput()

  const [samples, setSamples] = useState([])
  const [samplesError, setSamplesError] = useState(null)
  const [noisePreview, setNoisePreview] = useState(null)
  const [noiseLoading, setNoiseLoading] = useState(false)
  const [noiseError, setNoiseError] = useState(null)

  const [reconstructing, setReconstructing] = useState(false)
  const [reconstructError, setReconstructError] = useState(null)

  const noiseReqIdRef = useRef(0)
  const reconReqIdRef = useRef(0)
  const reconAbortRef = useRef(null)

  // Fetch curated MNIST sample gallery once
  useEffect(() => {
    const controller = new AbortController()
    let active = true
    studioService
      .getSamples(controller.signal)
      .then((res) => {
        if (!active) return
        setSamples(res.samples || [])
        setSamplesError(null)
      })
      .catch((err) => {
        if (!active || err?.name === 'AbortError') return
        setSamplesError(err?.message || 'Unable to load sample gallery.')
      })
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  // Debounced live noise preview synced to backend
  useEffect(() => {
    const fd = buildInputFormData(inputSource, noiseConfig)
    if (!fd) {
      return undefined
    }

    const reqId = ++noiseReqIdRef.current
    const controller = new AbortController()
    const timer = setTimeout(async () => {
      setNoiseLoading(true)
      setNoiseError(null)
      try {
        const res = await studioService.simulateNoise(fd, controller.signal)
        if (reqId !== noiseReqIdRef.current) return
        setNoisePreview(res)
      } catch (err) {
        if (err?.name === 'AbortError' || reqId !== noiseReqIdRef.current) return
        setNoiseError(err?.message || 'Failed to generate noise preview.')
      } finally {
        if (reqId === noiseReqIdRef.current) {
          setNoiseLoading(false)
        }
      }
    }, 180)

    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [inputSource, noiseConfig])

  const effectiveNoisePreview = buildInputFormData(inputSource, noiseConfig) ? noisePreview : null

  // Cleanup active reconstruction request on unmount
  useEffect(() => {
    return () => {
      reconAbortRef.current?.abort()
    }
  }, [])

  const runReconstruction = useCallback(async () => {
    if (reconstructing) return
    const cleanReferenceHint =
      inputSource.mode === 'sample' || (inputSource.mode === 'canvas' && noiseConfig.enabled)
        ? true
        : inputSource.mode === 'upload' && noiseConfig.enabled
          ? null
          : false

    const fd = buildInputFormData(inputSource, noiseConfig, {
      includeNoiseEnabled: true,
      ...(cleanReferenceHint !== null ? { has_clean_reference: cleanReferenceHint } : {}),
    })
    if (!fd) {
      setReconstructError('Select a sample, upload a PNG/JPEG, or draw a digit first.')
      return
    }

    reconAbortRef.current?.abort()
    const controller = new AbortController()
    reconAbortRef.current = controller
    const reqId = ++reconReqIdRef.current

    setReconstructing(true)
    setReconstructError(null)

    try {
      const res = await studioService.reconstruct(fd, controller.signal)
      if (reqId !== reconReqIdRef.current) return
      setLastResult(res)
    } catch (err) {
      if (err?.name === 'AbortError' || reqId !== reconReqIdRef.current) return
      setReconstructError(err?.message || 'Reconstruction failed.')
    } finally {
      if (reqId === reconReqIdRef.current) {
        setReconstructing(false)
      }
    }
  }, [reconstructing, inputSource, noiseConfig, setLastResult])

  const rerollSeed = useCallback(() => {
    const nextSeed = Math.floor(Math.random() * 1_000_000) + 1
    setNoiseConfig((prev) => ({ ...prev, seed: nextSeed }))
  }, [setNoiseConfig])

  const resetNoise = useCallback(() => {
    setNoiseConfig({
      enabled: true,
      noiseType: 'gaussian',
      intensity: 0.2,
      seed: 42,
    })
  }, [setNoiseConfig])

  return {
    samples,
    samplesError,
    noisePreview: effectiveNoisePreview,
    noiseLoading,
    noiseError,
    reconstructing,
    reconstructError,
    lastResult,
    runReconstruction,
    rerollSeed,
    resetNoise,
  }
}
