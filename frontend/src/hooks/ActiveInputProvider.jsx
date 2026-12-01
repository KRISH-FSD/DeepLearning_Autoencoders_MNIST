import { useEffect, useState } from 'react'
import { ActiveInputContext } from './useActiveInput'

export function ActiveInputProvider({ children }) {
  const [inputSource, setInputSource] = useState({
    mode: 'sample',
    sampleId: 'mnist_test_3',
    file: null,
    canvasBlob: null,
    previewUrl: null,
    invert: null,
    label: 'MNIST Test #3',
  })

  const [noiseConfig, setNoiseConfig] = useState({
    enabled: true,
    noiseType: 'gaussian',
    intensity: 0.2,
    seed: 42,
  })

  const [lastResult, setLastResult] = useState(null)

  useEffect(() => {
    return () => {
      if (inputSource.previewUrl && inputSource.previewUrl.startsWith('blob:')) {
        URL.revokeObjectURL(inputSource.previewUrl)
      }
    }
  }, [inputSource.previewUrl])

  return (
    <ActiveInputContext.Provider
      value={{
        inputSource,
        setInputSource,
        noiseConfig,
        setNoiseConfig,
        lastResult,
        setLastResult,
      }}
    >
      {children}
    </ActiveInputContext.Provider>
  )
}
