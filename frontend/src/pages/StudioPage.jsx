import exampleDigit from '../../../data/samples/mnist_test_3.png'
import { lazy, Suspense, useState } from 'react'
import { Link } from 'react-router-dom'
import { Download, Grid3x3, Layers, Play, RefreshCw, ScanLine, ZoomIn } from 'lucide-react'
import { Button } from '../components/Button'
import { PixelImage } from '../components/PixelImage'
import { StateNotice } from '../components/StateNotice'
import { Badge, Card } from '../components/Surface'
import { DrawingCanvas } from '../features/drawing-canvas/DrawingCanvas'
import { NoiseControls } from '../features/noise-simulator/NoiseControls'
import { ComparisonSlider } from '../features/restoration/ComparisonSlider'
import { SamplePicker } from '../features/restoration/SamplePicker'
import { UploadDropzone } from '../features/restoration/UploadDropzone'
import { useActiveInput } from '../hooks/useActiveInput'
import { useRestorationStudio } from '../hooks/useRestorationStudio'

const EvaluationPanel = lazy(() => import('../features/analytics/EvaluationPanel')
  .then((module) => ({ default: module.EvaluationPanel })))

export function StudioPage() {
  const { inputSource, setInputSource, noiseConfig, setNoiseConfig } = useActiveInput()
  const {
    samples,
    samplesError,
    noisePreview,
    noiseLoading,
    noiseError,
    reconstructing,
    reconstructError,
    lastResult,
    runReconstruction,
    rerollSeed,
    resetNoise,
  } = useRestorationStudio()

  const [inputTab, setInputTab] = useState(inputSource.mode || 'sample')
  const [compareMode, setCompareMode] = useState('slider') // 'slider' | 'side-by-side'
  const [zoom, setZoom] = useState(1)
  const [showGrid, setShowGrid] = useState(false)

  const handleSelectSample = (sample) => {
    setInputSource({
      mode: 'sample',
      sampleId: sample.id,
      file: null,
      canvasBlob: null,
      previewUrl: null,
      invert: false,
      label: `MNIST #${sample.label}`,
    })
  }

  const handleFileAccepted = (file) => {
    const url = URL.createObjectURL(file)
    setInputSource((prev) => ({
      mode: 'upload',
      sampleId: null,
      file,
      canvasBlob: null,
      previewUrl: url,
      invert: prev.mode === 'upload' ? prev.invert : null,
      label: file.name,
    }))
  }

  const handleCanvasExport = (blob, hasInk) => {
    setInputSource({
      mode: 'canvas',
      sampleId: null,
      file: null,
      canvasBlob: hasInk ? blob : null,
      previewUrl: null,
      invert: false,
      label: hasInk ? 'Handwritten Canvas' : 'Blank Canvas',
    })
  }

  const hasValidInput =
    (inputSource.mode === 'sample' && Boolean(inputSource.sampleId)) ||
    (inputSource.mode === 'upload' && Boolean(inputSource.file)) ||
    (inputSource.mode === 'canvas' && Boolean(inputSource.canvasBlob))

  const handleDownload = () => {
    if (!lastResult?.reconstructed_base64) return
    const link = document.createElement('a')
    link.href = lastResult.reconstructed_base64
    link.download = `reconstructed_${lastResult.request_id || 'digit'}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const selectedSample = samples.find((sample) => sample.id === inputSource.sampleId)
  const sourceImage = inputSource.mode === 'sample'
    ? selectedSample?.preview_base64 || (inputSource.sampleId === 'mnist_test_3' ? exampleDigit : null)
    : inputSource.previewUrl || noisePreview?.original_preview_base64
  const displayImage = lastResult?.reconstructed_base64 || sourceImage

  return (
    <div className="demo-sheet">
      <section className="demo-hero">
        <div className="hero-copy">
          <p className="section-kicker"><span />Interactive Demo</p>
          <h1 aria-label="Restore a handwritten digit">Restore a<br /><em>handwritten digit.</em></h1>
          <p className="hero-description">Draw a digit, add noise, and watch a trained autoencoder recover the strokes.</p>
          <div className="hero-actions">
          <Button
            size="md" className="run-action"
            onClick={runReconstruction}
            disabled={!hasValidInput || reconstructing}
          >
            {reconstructing ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                Reconstructing…
              </>
            ) : (
              <>
                <Play className="w-4 h-4" />
                Run AI Reconstruction
              </>
            )}
          </Button>
            <Link to="/intelligence-lab"><Layers size={16} />Inspect activations</Link>
          </div>
          {reconstructError ? (
              <StateNotice
                variant="error"
                title="Reconstruction Failed"
                message={reconstructError}
                actionLabel="Retry"
                onAction={runReconstruction}
              />
            ) : null}
        </div>
        <figure className="digit-display">
          <figcaption>{lastResult ? 'Reconstructed output' : 'Source preview'}</figcaption>
          <div className="digit-stage">
            {displayImage ? <img src={displayImage} alt={lastResult ? 'Latest reconstructed digit' : inputSource.label} /> : <span>Awaiting input</span>}
          </div>
          <div className="digit-readout"><span>{lastResult ? 'Inference time' : 'Noise intensity'}</span>
            <strong>{lastResult ? `${lastResult.timing.inference_ms} ms` : noiseConfig.enabled ? noiseConfig.intensity.toFixed(2) : 'Off'}</strong></div>
        </figure>
      </section>
      <div className="demo-controls">
        {/* Left Controls Column */}
        <div className="control-rail">
          <Card className="space-y-4">
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-sm font-semibold text-white">Digit source</h2>
              <Badge tone="neutral">{inputSource.label}</Badge>
            </div>

            <div
              role="tablist"
              aria-label="Input source mode"
              className="grid grid-cols-3 gap-1.5 bg-slate-900/90 p-1 rounded-xl border border-slate-800"
            >
              {[
                { id: 'sample', label: 'Samples' },
                { id: 'canvas', label: 'Draw Digit' },
                { id: 'upload', label: 'Upload PNG/JPG' },
              ].map((tab) => (
                <button
                  key={tab.id}
                  role="tab"
                  type="button"
                  aria-selected={inputTab === tab.id}
                  onClick={() => setInputTab(tab.id)}
                  className={`py-1.5 px-2 rounded-lg text-xs font-medium transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                    inputTab === tab.id
                      ? 'bg-cyan-400/15 text-cyan-300 border border-cyan-400/30'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {inputTab === 'sample' ? (
              <SamplePicker
                samples={samples}
                selectedSampleId={inputSource.mode === 'sample' ? inputSource.sampleId : null}
                error={samplesError}
                onSelect={handleSelectSample}
              />
            ) : null}

            {inputTab === 'canvas' ? (
              <DrawingCanvas onExportDigit={handleCanvasExport} disabled={reconstructing} />
            ) : null}

            {inputTab === 'upload' ? (
              <UploadDropzone
                selectedFileName={inputSource.mode === 'upload' ? inputSource.file?.name : null}
                invert={inputSource.invert}
                onInvertChange={(invert) =>
                  setInputSource((prev) => ({ ...prev, invert }))
                }
                onFileAccepted={handleFileAccepted}
              />
            ) : null}
          </Card>

          <NoiseControls
            noiseConfig={noiseConfig}
            onChange={setNoiseConfig}
            onRerollSeed={rerollSeed}
            onReset={resetNoise}
          />

        </div>

        {/* Right Primary Viewport Column */}
        <div className="output-rail">
          <Card className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-sm font-semibold text-white">Input signal</h2>
                <p className="text-xs text-slate-400">
                  Exact 28×28 corrupted tensor sent to the model
                </p>
              </div>
              {noiseLoading ? <Badge tone="cyan">Syncing preview…</Badge> : null}
            </div>

            {noiseError ? (
              <StateNotice variant="error" title="Noise Preview Error" message={noiseError} />
            ) : null}

            {!hasValidInput ? (
              <StateNotice
                variant="info"
                title="Waiting for Digit Input"
                message="Pick an MNIST sample, draw a non-blank digit on the canvas, or upload a PNG/JPEG file."
              />
            ) : noisePreview ? (
              <div className="grid grid-cols-3 gap-3">
                <div className="space-y-1.5">
                  <PixelImage
                    src={noisePreview.original_preview_base64}
                    alt="Original input preview"
                    className="aspect-square"
                  />
                  <p className="text-[11px] text-center text-slate-400">Original</p>
                </div>
                <div className="space-y-1.5">
                  <PixelImage
                    src={noisePreview.preprocessed_base64}
                    alt="Preprocessed 28x28 grayscale input"
                    showGrid={showGrid}
                    className="aspect-square"
                  />
                  <p className="text-[11px] text-center text-slate-400">Preprocessed (28×28)</p>
                </div>
                <div className="space-y-1.5">
                  <PixelImage
                    src={noisePreview.corrupted_base64}
                    alt="Exact corrupted input preview"
                    showGrid={showGrid}
                    className="aspect-square border-cyan-500/35"
                  />
                  <p className="text-[11px] text-center text-cyan-300">
                    Corrupted (Seed {noisePreview.seed})
                  </p>
                </div>
              </div>
            ) : null}
          </Card>

          <Card className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold text-white">
                  Reconstruction
                </h2>
                <p className="text-xs text-slate-400">
                  Compare the exact corrupted model input against the autoencoder output
                </p>
              </div>

              {lastResult ? (
                <div className="flex flex-wrap items-center gap-1.5">
                  <Button
                    size="sm"
                    variant={compareMode === 'slider' ? 'primary' : 'secondary'}
                    onClick={() => setCompareMode('slider')}
                  >
                    Slider
                  </Button>
                  <Button
                    size="sm"
                    variant={compareMode === 'side-by-side' ? 'primary' : 'secondary'}
                    onClick={() => setCompareMode('side-by-side')}
                  >
                    Side-by-Side
                  </Button>
                  <Button
                    size="sm"
                    variant={showGrid ? 'accent' : 'secondary'}
                    onClick={() => setShowGrid((g) => !g)}
                    aria-pressed={showGrid}
                  >
                    <Grid3x3 className="w-3.5 h-3.5" />
                    Grid
                  </Button>
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => setZoom((z) => (z === 1 ? 1.5 : z === 1.5 ? 2 : 1))}
                  >
                    <ZoomIn className="w-3.5 h-3.5" />
                    {zoom}×
                  </Button>
                  <Button size="sm" variant="secondary" onClick={handleDownload}>
                    <Download className="w-3.5 h-3.5" />
                    PNG
                  </Button>
                </div>
              ) : null}
            </div>

            {reconstructing ? (
              <StateNotice
                variant="loading"
                title="Executing TensorFlow/Keras Inference"
                message="Running forward pass through Auto_digit_encoder.h5…"
              />
            ) : null}

            {!lastResult && !reconstructing && !reconstructError ? (
              <div className="signal-field rounded-xl border border-dashed border-slate-800 bg-slate-950/60 p-8 text-center space-y-2">
                <ScanLine className="w-10 h-10 text-violet-300 mx-auto" />
                <p className="text-sm font-medium text-slate-200">Ready to Reconstruct</p>
                <p className="text-xs text-slate-400 max-w-md mx-auto">
                  Run reconstruction to compare the restored digit with its noisy input.
                </p>
              </div>
            ) : null}

            {lastResult ? (
              <div className="space-y-4">
                {compareMode === 'slider' ? (
                  <ComparisonSlider
                    beforeSrc={lastResult.corrupted_base64}
                    afterSrc={lastResult.reconstructed_base64}
                    showGrid={showGrid}
                    zoom={zoom}
                  />
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {[
                      { label: 'Original', src: lastResult.original_preview_base64 },
                      { label: 'Preprocessed', src: lastResult.preprocessed_base64 },
                      { label: 'Corrupted Input', src: lastResult.corrupted_base64 },
                      { label: 'AI Reconstructed', src: lastResult.reconstructed_base64 },
                    ].map((stage) => (
                      <div key={stage.label} className="space-y-1.5">
                        <PixelImage
                          src={stage.src}
                          alt={stage.label}
                          showGrid={showGrid}
                          zoom={zoom}
                          className="aspect-square"
                        />
                        <p className="text-[11px] font-medium text-center text-slate-300">
                          {stage.label}
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-slate-800/80 text-xs">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone="cyan">Inference: {lastResult.timing.inference_ms} ms</Badge>
                    <Badge tone="neutral">Total: {lastResult.timing.total_ms} ms</Badge>
                    <Badge tone="purple">{lastResult.model_version}</Badge>
                  </div>
                  <span className="font-mono text-[11px] text-slate-400">
                    {lastResult.request_id}
                  </span>
                </div>

                <StateNotice
                  variant={lastResult.has_clean_reference ? 'info' : 'warning'}
                  title={
                    lastResult.has_clean_reference
                      ? 'Clean Reference Available'
                      : 'No Ground-Truth Reference'
                  }
                  message={lastResult.reference_notice}
                />
              </div>
            ) : null}
          </Card>

          {lastResult && <Suspense fallback={<StateNotice variant="loading" title="Loading evaluation…" />}><EvaluationPanel result={lastResult} /></Suspense>}
        </div>
      </div>
    </div>
  )
}

