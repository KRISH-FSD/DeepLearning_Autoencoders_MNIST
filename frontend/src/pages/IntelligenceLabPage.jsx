import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { ProcessingFlow } from '../features/intelligence-lab/ProcessingFlow'
import { PixelImage } from '../components/PixelImage'
import { StateNotice } from '../components/StateNotice'
import { Badge, Card } from '../components/Surface'
import { ArchitectureDiagram } from '../features/intelligence-lab/ArchitectureDiagram'
import { useActiveInput } from '../hooks/useActiveInput'
import { buildInputFormData } from '../hooks/useRestorationStudio'
import { studioService } from '../services/studioService'

export function IntelligenceLabPage() {
  const { inputSource, noiseConfig } = useActiveInput()
  const [modelInfo, setModelInfo] = useState(null)
  const [modelError, setModelError] = useState(null)

  const [selectedLayer, setSelectedLayer] = useState('max_pooling2d_3')
  const [maxChannels, setMaxChannels] = useState(16)
  const [selectedChannelIdx, setSelectedChannelIdx] = useState(0)

  const [activations, setActivations] = useState(null)
  const [actLoading, setActLoading] = useState(false)
  const [actError, setActError] = useState(null)
  const reqIdRef = useRef(0)

  useEffect(() => {
    const controller = new AbortController()
    let active = true
    studioService
      .getModelInfo(controller.signal)
      .then((info) => {
        if (!active) return
        setModelInfo(info)
        if (info?.bottleneck_layer) {
          setSelectedLayer(info.bottleneck_layer)
        }
      })
      .catch((err) => {
        if (!active || err?.name === 'AbortError') return
        setModelError(err?.message || 'Unable to load model metadata.')
      })
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  useEffect(() => {
    if (!modelInfo) return undefined
    const fd = buildInputFormData(inputSource, noiseConfig, {
      includeNoiseEnabled: true,
      layer_name: selectedLayer,
      max_channels: maxChannels,
    })
    if (!fd) return undefined

    const reqId = ++reqIdRef.current
    const controller = new AbortController()

    async function loadActivations() {
      setActLoading(true)
      setActError(null)
      setActivations(null)
      try {
        const res = await studioService.extractActivations(fd, controller.signal)
        if (reqId !== reqIdRef.current) return
        setActivations(res)
        setSelectedChannelIdx(0)
      } catch (err) {
        if (err?.name === 'AbortError' || reqId !== reqIdRef.current) return
        setActError(err?.message || 'Activation extraction failed.')
      } finally {
        if (reqId === reqIdRef.current) {
          setActLoading(false)
        }
      }
    }

    loadActivations()
    return () => {
      controller.abort()
    }
  }, [modelInfo, inputSource, noiseConfig, selectedLayer, maxChannels])

  const activeLayerMeta = modelInfo?.layers?.find((l) => l.name === selectedLayer)
  const activeChannel = activations?.channels?.[selectedChannelIdx] || activations?.channels?.[0]

  return (
    <div className="analysis-sheet space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>

          <h1 className="font-display text-3xl font-bold text-white mt-2">What Happens in a Conversation</h1>
          <p className="text-sm text-slate-400">
            Follow one image request from handwritten pixels to a restored digit.
          </p>
        </div>

        <Link className="inline-flex gap-2 items-center text-sm text-cyan-300" to="/">

            <ArrowLeft className="w-4 h-4" />
            Change input
        </Link>
      </div>

      <ProcessingFlow />

      {modelError ? (
        <StateNotice variant="error" title="Model Metadata Unavailable" message={modelError} />
      ) : null}

      {!modelInfo && !modelError ? (
        <StateNotice variant="loading" title="Loading verified model architecture…" />
      ) : null}

      {modelInfo ? (
        <>
          <ArchitectureDiagram
            modelInfo={modelInfo}
            selectedLayerName={selectedLayer}
            onSelectLayer={setSelectedLayer}
          />

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            <Card className="lg:col-span-4 space-y-4">
              <div className="flex items-center justify-between gap-2">
                <h2 className="text-sm font-semibold text-white">Selected Layer Details</h2>
                {activeLayerMeta ? (
                  <Badge tone={activeLayerMeta.stage === 'bottleneck' ? 'purple' : 'cyan'}>
                    {activeLayerMeta.stage}
                  </Badge>
                ) : null}
              </div>

              {activeLayerMeta ? (
                <dl className="space-y-2 text-xs">
                  <div className="flex justify-between">
                    <dt className="text-slate-400">Layer Name</dt>
                    <dd className="font-mono text-white">{activeLayerMeta.name}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-400">Layer Type</dt>
                    <dd className="font-mono text-slate-200">{activeLayerMeta.type}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-400">Output Shape</dt>
                    <dd className="font-mono text-cyan-300">
                      (1, {activeLayerMeta.output_shape.join(', ')})
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-slate-400">Parameters</dt>
                    <dd className="font-mono text-slate-200">{activeLayerMeta.params}</dd>
                  </div>
                  <p className="pt-2 border-t border-slate-800 text-slate-300 leading-relaxed">
                    {activeLayerMeta.description}
                  </p>
                </dl>
              ) : null}

              <div className="pt-2 border-t border-slate-800 space-y-2">
                <label htmlFor="channel-cap" className="block text-xs font-medium text-slate-300">
                  Max Displayed Channels ({maxChannels})
                </label>
                <select
                  id="channel-cap"
                  value={maxChannels}
                  onChange={(e) => setMaxChannels(Number(e.target.value))}
                  className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-1.5 text-xs text-slate-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
                >
                  <option value={8}>8 channels</option>
                  <option value={16}>16 channels</option>
                  <option value={32}>32 channels (max bound)</option>
                </select>
              </div>

              {activations?.input_preview_base64 ? (
                <div className="pt-2 border-t border-slate-800 space-y-2">
                  <p className="text-xs font-medium text-slate-300">Active Input Tensor</p>
                  <div className="flex items-center gap-3">
                    <PixelImage
                      src={activations.input_preview_base64}
                      alt="Active input fed into layer extractor"
                      className="w-16 h-16 shrink-0"
                    />
                    <div className="text-xs text-slate-400 space-y-0.5">
                      <p className="text-slate-200 font-medium">{inputSource.label}</p>
                      <p>
                        Noise: {noiseConfig.enabled ? `${noiseConfig.noiseType} (${noiseConfig.intensity})` : 'Off'}
                      </p>
                      <p className="font-mono text-[11px] text-cyan-300">
                        Extract: {activations.extraction_ms} ms
                      </p>
                    </div>
                  </div>
                </div>
              ) : null}
            </Card>

            <Card className="lg:col-span-8 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="text-sm font-semibold text-white">Real Feature Map Gallery</h2>
                  <p className="text-xs text-slate-400">
                    {activations
                      ? `Showing ${activations.returned_channels} of ${activations.channel_count} channels from ${activations.layer_name}`
                      : 'Select a layer to inspect intermediate activations'}
                  </p>
                </div>
                {activations?.truncated ? (
                  <Badge tone="warning">Bounded payload ({activations.returned_channels}/{activations.channel_count})</Badge>
                ) : null}
              </div>

              {actLoading ? (
                <StateNotice variant="loading" title={`Extracting ${selectedLayer} activations…`} />
              ) : null}
              {actError ? (
                <StateNotice variant="error" title="Activation Extraction Error" message={actError} />
              ) : null}

              {activations && !actLoading ? (
                <>
                  <div className="grid grid-cols-4 sm:grid-cols-8 gap-2">
                    {activations.channels.map((ch, idx) => {
                      const isPicked = idx === selectedChannelIdx
                      return (
                        <button
                          key={ch.index}
                          type="button"
                          onClick={() => setSelectedChannelIdx(idx)}
                          className={`rounded-xl p-1.5 border transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                            isPicked
                              ? 'border-purple-400 bg-purple-500/15'
                              : 'border-slate-800 bg-slate-950/70 hover:border-slate-600'
                          }`}
                        >
                          <img
                            src={ch.map_base64}
                            alt={`${activations.layer_name} channel ${ch.index}`}
                            className="w-full aspect-square object-contain rounded bg-black pixelated"
                          />
                          <span className="mt-1 block text-[10px] font-mono text-center text-slate-300">
                            ch #{ch.index}
                          </span>
                        </button>
                      )
                    })}
                  </div>

                  {activeChannel ? (
                    <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-4 flex flex-col sm:flex-row items-center gap-4">
                      <PixelImage
                        src={activeChannel.map_base64}
                        alt={`Zoomed channel ${activeChannel.index}`}
                        className="w-24 h-24 shrink-0"
                      />
                      <dl className="grid grid-cols-2 sm:grid-cols-4 gap-4 flex-1 w-full text-xs">
                        <div>
                          <dt className="text-slate-400">Channel</dt>
                          <dd className="font-mono text-sm font-semibold text-purple-300">
                            #{activeChannel.index}
                          </dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">Min / Max</dt>
                          <dd className="font-mono text-sm text-white">
                            {activeChannel.min.toFixed(2)} / {activeChannel.max.toFixed(2)}
                          </dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">Mean Activation</dt>
                          <dd className="font-mono text-sm text-cyan-300">
                            {activeChannel.mean.toFixed(4)}
                          </dd>
                        </div>
                        <div>
                          <dt className="text-slate-400">ReLU Sparsity</dt>
                          <dd className="font-mono text-sm text-slate-200">
                            {(activeChannel.sparsity * 100).toFixed(1)}%
                          </dd>
                        </div>
                      </dl>
                    </div>
                  ) : null}
                </>
              ) : null}
            </Card>
          </div>
        </>
      ) : null}
    </div>
  )
}
