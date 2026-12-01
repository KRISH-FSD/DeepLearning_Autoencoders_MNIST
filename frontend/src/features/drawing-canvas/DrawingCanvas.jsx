import { useCallback, useEffect, useRef, useState } from 'react'
import { Eraser, PenTool, RotateCcw, Trash2 } from 'lucide-react'
import { Button } from '../../components/Button'
import { Badge } from '../../components/Surface'

const CANVAS_SIZE = 224
const MODEL_DIM = 28

export function DrawingCanvas({ onExportDigit, disabled = false }) {
  const canvasRef = useRef(null)
  const drawingRef = useRef(false)
  const historyRef = useRef([])

  const [tool, setTool] = useState('draw') // 'draw' | 'erase'
  const [brushSize, setBrushSize] = useState(18)
  const [hasInk, setHasInk] = useState(false)
  const [canUndo, setCanUndo] = useState(false)

  const clearCanvasToBlack = useCallback(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    ctx.fillStyle = '#000000'
    ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE)
  }, [])

  useEffect(() => {
    clearCanvasToBlack()
  }, [clearCanvasToBlack])

  const detectHasInk = useCallback(() => {
    const canvas = canvasRef.current
    if (!canvas) return false
    const ctx = canvas.getContext('2d')
    if (!ctx) return false
    const { data } = ctx.getImageData(0, 0, CANVAS_SIZE, CANVAS_SIZE)
    for (let i = 0; i < data.length; i += 4) {
      if (data[i] > 18 || data[i + 1] > 18 || data[i + 2] > 18) {
        return true
      }
    }
    return false
  }, [])

  const exportToModelPng = useCallback(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const inkPresent = detectHasInk()
    setHasInk(inkPresent)
    if (!inkPresent) {
      onExportDigit(null, false)
      return
    }

    const offscreen = document.createElement('canvas')
    offscreen.width = MODEL_DIM
    offscreen.height = MODEL_DIM
    const octx = offscreen.getContext('2d')
    if (!octx) return
    octx.imageSmoothingEnabled = true
    octx.imageSmoothingQuality = 'high'
    octx.drawImage(canvas, 0, 0, MODEL_DIM, MODEL_DIM)

    offscreen.toBlob((blob) => {
      if (blob) {
        onExportDigit(blob, true)
      }
    }, 'image/png')
  }, [detectHasInk, onExportDigit])

  const getPointerPos = (e) => {
    const canvas = canvasRef.current
    const rect = canvas.getBoundingClientRect()
    const scaleX = CANVAS_SIZE / rect.width
    const scaleY = CANVAS_SIZE / rect.height
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    }
  }

  const handlePointerDown = (e) => {
    if (disabled) return
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!canvas || !ctx) return

    e.currentTarget.setPointerCapture?.(e.pointerId)
    const snapshot = ctx.getImageData(0, 0, CANVAS_SIZE, CANVAS_SIZE)
    historyRef.current = [...historyRef.current.slice(-14), snapshot]
    setCanUndo(true)

    const { x, y } = getPointerPos(e)
    drawingRef.current = true
    ctx.beginPath()
    ctx.moveTo(x, y)
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'
    ctx.lineWidth = brushSize
    ctx.strokeStyle = tool === 'erase' ? '#000000' : '#ffffff'
    ctx.lineTo(x + 0.01, y + 0.01)
    ctx.stroke()
  }

  const handlePointerMove = (e) => {
    if (!drawingRef.current || disabled) return
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!ctx) return
    const { x, y } = getPointerPos(e)
    ctx.lineTo(x, y)
    ctx.stroke()
  }

  const finishStroke = () => {
    if (!drawingRef.current) return
    drawingRef.current = false
    exportToModelPng()
  }

  const handleUndo = () => {
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!ctx || historyRef.current.length === 0) return
    const previous = historyRef.current.pop()
    if (previous) {
      ctx.putImageData(previous, 0, 0)
    }
    setCanUndo(historyRef.current.length > 0)
    exportToModelPng()
  }

  const handleClear = () => {
    historyRef.current = []
    setCanUndo(false)
    clearCanvasToBlack()
    setHasInk(false)
    onExportDigit(null, false)
  }

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-1.5">
          <Button
            size="sm"
            variant={tool === 'draw' ? 'primary' : 'secondary'}
            onClick={() => setTool('draw')}
            aria-pressed={tool === 'draw'}
          >
            <PenTool className="w-3.5 h-3.5" />
            Draw
          </Button>
          <Button
            size="sm"
            variant={tool === 'erase' ? 'accent' : 'secondary'}
            onClick={() => setTool('erase')}
            aria-pressed={tool === 'erase'}
          >
            <Eraser className="w-3.5 h-3.5" />
            Erase
          </Button>
        </div>

        <div className="flex items-center gap-1.5">
          <Button
            size="sm"
            variant="ghost"
            onClick={handleUndo}
            disabled={!canUndo}
            aria-label="Undo last stroke"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Undo
          </Button>
          <Button
            size="sm"
            variant="ghost"
            onClick={handleClear}
            disabled={!hasInk && !canUndo}
            aria-label="Clear drawing canvas"
          >
            <Trash2 className="w-3.5 h-3.5" />
            Clear
          </Button>
        </div>
      </div>

      <div className="flex flex-col items-center gap-2">
        <canvas
          ref={canvasRef}
          width={CANVAS_SIZE}
          height={CANVAS_SIZE}
          aria-label="Handwritten digit drawing canvas"
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={finishStroke}
          onPointerCancel={finishStroke}
          className="w-56 h-56 rounded-xl border-2 border-slate-700 bg-black cursor-crosshair touch-none shadow-inner"
        />
        <div className="w-full max-w-[224px] flex items-center justify-between text-xs text-slate-400">
          <label htmlFor="brush-size" className="font-medium">
            Brush ({brushSize}px)
          </label>
          <input
            id="brush-size"
            type="range"
            min={10}
            max={28}
            step={2}
            value={brushSize}
            onChange={(e) => setBrushSize(Number(e.target.value))}
            className="w-28 accent-cyan-400 cursor-pointer"
          />
        </div>
      </div>

      <div className="flex items-center justify-between text-xs">
        <span className="text-slate-400">White stroke on black · MNIST 28×28</span>
        {hasInk ? (
          <Badge tone="success">Ink detected</Badge>
        ) : (
          <Badge tone="warning">Blank canvas</Badge>
        )}
      </div>
    </div>
  )
}
