import { useRef, useState } from 'react'
import { Upload } from 'lucide-react'
import { ALLOWED_UPLOAD_MIME_TYPES, MAX_UPLOAD_BYTES } from '../../config/constants'
import { StateNotice } from '../../components/StateNotice'

export function UploadDropzone({ selectedFileName, invert, onInvertChange, onFileAccepted }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)
  const [clientError, setClientError] = useState(null)

  const validateAndAccept = (file) => {
    if (!file) return
    if (!ALLOWED_UPLOAD_MIME_TYPES.includes(file.type)) {
      setClientError('Only PNG and JPEG images are accepted (SVG, archives, and models are blocked).')
      return
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setClientError('File exceeds the 5 MB upload limit.')
      return
    }
    setClientError(null)
    onFileAccepted(file)
  }

  return (
    <div className="space-y-3">
      <div
        role="button"
        tabIndex={0}
        aria-label="Upload PNG or JPEG digit image"
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            inputRef.current?.click()
          }
        }}
        onDragOver={(e) => {
          e.preventDefault()
          setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault()
          setDragging(false)
          validateAndAccept(e.dataTransfer.files?.[0])
        }}
        className={`rounded-xl border-2 border-dashed p-5 text-center transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
          dragging
            ? 'border-cyan-400 bg-cyan-500/10'
            : 'border-slate-700 bg-slate-900/50 hover:border-slate-500'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".png,.jpg,.jpeg,image/png,image/jpeg"
          onChange={(e) => validateAndAccept(e.target.files?.[0])}
          className="hidden"
        />
        <Upload className="w-6 h-6 text-cyan-300 mx-auto mb-2" />
        <p className="text-xs font-medium text-slate-200">
          {selectedFileName || 'Drop a PNG or JPEG digit here, or click to browse'}
        </p>
        <p className="text-[11px] text-slate-400 mt-1">Max 5 MB · Preprocessed to 28×28 grayscale</p>
      </div>

      <div className="flex items-center justify-between gap-2 text-xs">
        <span className="text-slate-400 font-medium">Polarity</span>
        <div className="flex items-center gap-1 bg-slate-900 p-1 rounded-lg border border-slate-800">
          {[
            { label: 'Auto', val: null },
            { label: 'White Ink', val: false },
            { label: 'Invert', val: true },
          ].map((opt) => (
            <button
              key={opt.label}
              type="button"
              onClick={() => onInvertChange(opt.val)}
              className={`px-2 py-1 rounded text-[11px] font-medium cursor-pointer ${
                invert === opt.val ? 'bg-cyan-400/20 text-cyan-300' : 'text-slate-400 hover:text-white'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {clientError ? <StateNotice variant="error" title="Invalid Upload" message={clientError} /> : null}
    </div>
  )
}
