import { Dices, RotateCcw } from 'lucide-react'
import { Button } from '../../components/Button'
import { Slider } from '../../components/Slider'
import { Badge, Card } from '../../components/Surface'
import { StateNotice } from '../../components/StateNotice'

const NOISE_MODES = [
  { id: 'gaussian', label: 'Gaussian (Trained)', experimental: false },
  { id: 'salt_pepper', label: 'Salt & Pepper', experimental: true },
  { id: 'blur', label: 'Gaussian Blur', experimental: true },
  { id: 'occlusion', label: 'Cutout Mask', experimental: true },
]

export function NoiseControls({
  noiseConfig,
  onChange,
  onRerollSeed,
  onReset,
}) {
  const activeMode = NOISE_MODES.find((m) => m.id === noiseConfig.noiseType) || NOISE_MODES[0]

  return (
    <Card className="space-y-4">
      <div className="flex items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold text-white">Noise Simulation</h2>
          <p className="text-xs text-slate-400">Training baseline: Gaussian σ = 0.20</p>
        </div>

        <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-200 cursor-pointer">
          <input
            type="checkbox"
            checked={noiseConfig.enabled}
            onChange={(e) => onChange({ ...noiseConfig, enabled: e.target.checked })}
            className="w-4 h-4 rounded accent-cyan-400 cursor-pointer"
          />
          Enable Noise
        </label>
      </div>

      <div className="grid grid-cols-2 gap-1.5" role="group" aria-label="Noise corruption mode">
        {NOISE_MODES.map((mode) => {
          const selected = noiseConfig.noiseType === mode.id
          return (
            <button
              key={mode.id}
              type="button"
              disabled={!noiseConfig.enabled}
              onClick={() => onChange({ ...noiseConfig, noiseType: mode.id })}
              className={`px-2.5 py-2 rounded-lg text-left text-xs border transition-colors cursor-pointer disabled:opacity-45 disabled:cursor-not-allowed focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                selected
                  ? 'bg-cyan-400/12 border-cyan-400/40 text-cyan-200'
                  : 'bg-slate-900/70 border-slate-800 text-slate-300 hover:border-slate-700'
              }`}
            >
              <span className="block font-medium">{mode.label}</span>
              {mode.experimental ? (
                <span className="text-[10px] text-amber-300">Experimental</span>
              ) : (
                <span className="text-[10px] text-emerald-300">Trained Baseline</span>
              )}
            </button>
          )
        })}
      </div>

      {noiseConfig.enabled && activeMode.experimental ? (
        <StateNotice
          variant="warning"
          title="Experimental Stress Test"
          message="The autoencoder was trained exclusively on Gaussian noise; non-Gaussian corruptions are stress tests only."
        />
      ) : null}

      <Slider
        id="noise-intensity-slider"
        label="Corruption Intensity"
        value={noiseConfig.intensity}
        min={0}
        max={1}
        step={0.05}
        valueLabel={noiseConfig.intensity.toFixed(2)}
        disabled={!noiseConfig.enabled}
        onChange={(intensity) => onChange({ ...noiseConfig, intensity })}
      />

      <div className="flex flex-wrap items-center justify-between gap-2 pt-1 border-t border-slate-800/80">
        <div className="flex items-center gap-2 text-xs">
          <span className="text-slate-400">Seed</span>
          <Badge tone="neutral" className="font-mono">
            {noiseConfig.seed}
          </Badge>
        </div>

        <div className="flex items-center gap-1.5">
          <Button
            size="sm"
            variant="secondary"
            disabled={!noiseConfig.enabled}
            onClick={onRerollSeed}
          >
            <Dices className="w-3.5 h-3.5" />
            New Realization
          </Button>
          <Button size="sm" variant="ghost" onClick={onReset}>
            <RotateCcw className="w-3.5 h-3.5" />
            Reset
          </Button>
        </div>
      </div>
    </Card>
  )
}
