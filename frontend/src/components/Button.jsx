export function Button({
  children,
  variant = 'primary',
  size = 'md',
  className = '',
  disabled = false,
  type = 'button',
  ...props
}) {
  const variants = {
    primary:
      'bg-cyan-400 text-slate-950 font-semibold hover:bg-cyan-300 active:bg-cyan-500 shadow-sm shadow-cyan-500/20',
    secondary:
      'bg-slate-800/90 text-slate-100 border border-slate-700/80 hover:bg-slate-700/80 hover:border-slate-600',
    accent:
      'bg-purple-500/20 text-purple-200 border border-purple-400/40 hover:bg-purple-500/30',
    ghost:
      'bg-transparent text-slate-300 hover:text-white hover:bg-slate-800/60',
    danger:
      'bg-rose-500/15 text-rose-200 border border-rose-500/40 hover:bg-rose-500/25',
  }

  const sizes = {
    sm: 'px-3 py-1.5 text-xs rounded-lg',
    md: 'px-4 py-2 text-sm rounded-xl',
    lg: 'px-5 py-2.5 text-sm rounded-xl',
  }

  return (
    <button
      type={type}
      disabled={disabled}
      className={`inline-flex items-center justify-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 focus-visible:ring-offset-2 focus-visible:ring-offset-[#070b14] disabled:opacity-45 disabled:cursor-not-allowed cursor-pointer ${variants[variant] || variants.primary} ${sizes[size] || sizes.md} ${className}`}
      {...props}
    >
      {children}
    </button>
  )
}
