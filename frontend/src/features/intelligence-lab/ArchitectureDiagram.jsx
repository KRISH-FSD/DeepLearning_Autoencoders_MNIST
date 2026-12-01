import { Cpu, Layers } from 'lucide-react'
import { Badge, Card } from '../../components/Surface'

export function ArchitectureDiagram({ modelInfo, selectedLayerName, onSelectLayer }) {
  const layers = modelInfo?.layers || []

  const stageStyles = {
    encoder: {
      border: 'border-cyan-500/35',
      selected: 'border-cyan-300 bg-cyan-400/15 ring-2 ring-cyan-400/30',
      badge: 'cyan',
    },
    bottleneck: {
      border: 'border-purple-500/50',
      selected: 'border-purple-300 bg-purple-500/20 ring-2 ring-purple-400/40',
      badge: 'purple',
    },
    decoder: {
      border: 'border-indigo-400/35',
      selected: 'border-cyan-300 bg-cyan-400/15 ring-2 ring-cyan-400/30',
      badge: 'neutral',
    },
    output: {
      border: 'border-emerald-400/40',
      selected: 'border-emerald-300 bg-emerald-500/15 ring-2 ring-emerald-400/30',
      badge: 'success',
    },
  }

  return (
    <Card className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-purple-300" />
          <div>
            <h2 className="text-sm font-semibold text-white">
              Verified Autoencoder Layer Graph
            </h2>
            <p className="text-xs text-slate-400">
              Click any layer to extract real activation maps · {modelInfo.total_params.toLocaleString()} total params
            </p>
          </div>
        </div>
        <Badge tone="purple">
          Bottleneck: {modelInfo.bottleneck_layer} ({modelInfo.bottleneck_shape?.join('×')})
        </Badge>
      </div>

      <div
        role="listbox"
        aria-label="Model architecture layers"
        className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-9 gap-2"
      >
        {layers.map((layer) => {
          const isSelected = layer.name === selectedLayerName
          const st = stageStyles[layer.stage] || stageStyles.decoder
          return (
            <button
              key={layer.name}
              type="button"
              role="option"
              aria-selected={isSelected}
              onClick={() => onSelectLayer(layer.name)}
              className={`rounded-xl border p-2.5 text-left transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                isSelected
                  ? st.selected
                  : `bg-slate-950/75 hover:bg-slate-900 ${st.border}`
              }`}
            >
              <div className="flex items-center justify-between gap-1 mb-1">
                <span className="font-mono text-[10px] text-slate-400">#{layer.index + 1}</span>
                <Badge tone={st.badge} className="text-[10px] px-1.5 py-0">
                  {layer.stage}
                </Badge>
              </div>
              <p className="font-mono text-xs font-semibold text-white truncate">{layer.name}</p>
              <p className="text-[11px] text-slate-400 truncate">{layer.type}</p>
              <p className="font-mono text-[11px] text-cyan-300 mt-1.5">
                {layer.output_shape.join('×')}
              </p>
              <p className="font-mono text-[10px] text-slate-400">{layer.params} params</p>
            </button>
          )
        })}
      </div>

      <p className="text-[11px] text-slate-400 flex items-center gap-1.5">
        <Layers className="w-3.5 h-3.5 text-slate-400" />
        Layer metadata and tensor shapes are read directly from the loaded Keras graph ({modelInfo.framework}).
      </p>
    </Card>
  )
}
