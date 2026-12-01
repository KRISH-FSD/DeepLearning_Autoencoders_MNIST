import { StateNotice } from '../../components/StateNotice'

export function SamplePicker({ samples, selectedSampleId, error, onSelect }) {
  if (error) {
    return <StateNotice variant="error" title="Sample Gallery Unavailable" message={error} />
  }

  if (!samples || samples.length === 0) {
    return <StateNotice variant="loading" title="Loading MNIST test samples…" />
  }

  return (
    <div className="grid grid-cols-5 gap-2" role="listbox" aria-label="Curated MNIST digit samples">
      {samples.map((sample) => {
        const isSelected = selectedSampleId === sample.id
        return (
          <button
            key={sample.id}
            type="button"
            role="option"
            aria-selected={isSelected}
            onClick={() => onSelect(sample)}
            className={`group rounded-xl p-1.5 border transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
              isSelected
                ? 'border-cyan-400 bg-cyan-400/12'
                : 'border-slate-800 bg-slate-950/80 hover:border-slate-600'
            }`}
          >
            <img
              src={sample.preview_base64}
              alt={`MNIST test digit ${sample.label}`}
              className="w-full aspect-square object-contain rounded bg-black pixelated"
            />
            <span className="mt-1 block text-[11px] font-mono text-center text-slate-300">
              #{sample.label}
            </span>
          </button>
        )
      })}
    </div>
  )
}
