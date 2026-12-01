import { useState } from 'react'
import { Aperture, Grid2x2, Layers3, ScanLine } from 'lucide-react'

const stages = [
  { name: 'Prepare', icon: ScanLine, detail: 'The server converts the digit to grayscale, scales its pixels to 0–1 and prepares a 28 × 28 input. Enabled noise is applied before inference.' },
  { name: 'Encode', icon: Layers3, detail: 'Convolutions detect local patterns. Pooling reduces the spatial dimensions while preserving features that describe the strokes.' },
  { name: 'Compress', icon: Grid2x2, detail: 'At the bottleneck, eight 7 × 7 feature maps describe the digit. Select the bottleneck layer below to inspect its response to your input.' },
  { name: 'Restore', icon: Aperture, detail: 'Upsampling and convolution rebuild the image. The server clips the output to 0–1 and returns the restored digit at its original 28 × 28 model resolution.' },
]

export function ProcessingFlow() {
  const [selected, setSelected] = useState(0)
  return (
    <section className="flow-board glass-panel" aria-label="Image processing stages">
      <div className="flow-track">
        {stages.map(({ name, icon: Icon }, index) => (
          <button key={name} type="button" aria-pressed={index === selected} onClick={() => setSelected(index)}>
            <Icon aria-hidden="true" /><span>{name}</span>
          </button>
        ))}
      </div>
      <p aria-live="polite"><strong>{stages[selected].name}</strong>{stages[selected].detail}</p>
    </section>
  )
}
