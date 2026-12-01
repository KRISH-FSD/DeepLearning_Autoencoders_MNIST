export function PixelImage({
  src,
  alt,
  showGrid = false,
  pixelated = true,
  zoom = 1,
  className = '',
}) {
  return (
    <div
      className={`relative overflow-hidden rounded-xl bg-black border border-slate-800 flex items-center justify-center ${className}`}
    >
      <img
        src={src}
        alt={alt}
        style={{ transform: `scale(${zoom})`, transformOrigin: 'center center' }}
        className={`w-full h-full object-contain transition-transform duration-150 ${pixelated ? 'pixelated' : ''}`}
      />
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
    </div>
  )
}
