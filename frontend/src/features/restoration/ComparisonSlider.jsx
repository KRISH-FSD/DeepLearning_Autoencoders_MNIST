import { useState } from 'react'
import { MoveHorizontal } from 'lucide-react'

export function ComparisonSlider({
  beforeSrc,
  afterSrc,
  beforeLabel = 'Corrupted Input',
  afterLabel = 'AI Reconstructed',
  showGrid = false,
  zoom = 1,
}) {
  const [position, setPosition] = useState(50)

  const updateFromPointer = (clientX, container) => {
    const rect = container.getBoundingClientRect()
    const pct = ((clientX - rect.left) / rect.width) * 100
    setPosition(Math.min(100, Math.max(0, Math.round(pct))))
  }

  return (
    <div className="space-y-3">
      <div
        role="slider"
        tabIndex={0}
        aria-label="Before and after reconstruction comparison slider"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={position}
        onKeyDown={(e) => {
          if (e.key === 'ArrowLeft') setPosition((p) => Math.max(0, p - 5))
          if (e.key === 'ArrowRight') setPosition((p) => Math.min(100, p + 5))
          if (e.key === 'Home') setPosition(0)
          if (e.key === 'End') setPosition(100)
        }}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture?.(e.pointerId)
          updateFromPointer(e.clientX, e.currentTarget)
        }}
        onPointerMove={(e) => {
          if (e.buttons === 1 || e.pointerType === 'touch') {
            updateFromPointer(e.clientX, e.currentTarget)
          }
        }}
        className="relative w-full max-w-[300px] aspect-square mx-auto overflow-hidden rounded-2xl border border-slate-700 bg-black select-none touch-none cursor-ew-resize focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
      >
        {/* After (Reconstructed) Base Layer */}
        <img
          src={afterSrc}
          alt={afterLabel}
          style={{ transform: `scale(${zoom})`, transformOrigin: 'center center' }}
          className="absolute inset-0 w-full h-full object-contain pixelated pointer-events-none"
        />

        {/* Before (Corrupted) Clipped Overlay */}
        <div
          className="absolute inset-0 overflow-hidden pointer-events-none"
          style={{ clipPath: `inset(0 ${100 - position}% 0 0)` }}
        >
          <img
            src={beforeSrc}
            alt={beforeLabel}
            style={{ transform: `scale(${zoom})`, transformOrigin: 'center center' }}
            className="w-full h-full object-contain pixelated bg-black"
          />
        </div>

        {showGrid ? (
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0"
            style={{
              backgroundImage:
                'linear-gradient(to right, rgba(34,211,238,0.18) 1px, transparent 1px), linear-gradient(to bottom, rgba(34,211,238,0.18) 1px, transparent 1px)',
              backgroundSize: 'calc(100% / 28) calc(100% / 28)',
            }}
          />
        ) : null}

        {/* Vertical Divider Line + Handle */}
        <div
          aria-hidden="true"
          style={{ left: `${position}%` }}
          className="absolute top-0 bottom-0 w-0.5 bg-cyan-400 -translate-x-1/2 pointer-events-none"
        >
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-cyan-400 text-slate-950 flex items-center justify-center shadow-lg">
            <MoveHorizontal className="w-4 h-4" />
          </div>
        </div>

        <span className="absolute top-2.5 left-2.5 px-2 py-0.5 rounded bg-slate-950/85 text-[10px] font-mono text-slate-200 border border-slate-700">
          {beforeLabel}
        </span>
        <span className="absolute top-2.5 right-2.5 px-2 py-0.5 rounded bg-slate-950/85 text-[10px] font-mono text-cyan-300 border border-cyan-500/40">
          {afterLabel}
        </span>
      </div>

      <p className="text-center text-xs text-slate-400">
        Drag slider or use Left/Right arrow keys · Split at{' '}
        <span className="font-mono text-cyan-300">{position}%</span>
      </p>
    </div>
  )
}
