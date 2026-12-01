export function Card({ children, className = '', as: Component = 'section' }) {
  return (
    <Component className={`glass-panel rounded-2xl p-5 ${className}`}>
      {children}
    </Component>
  )
}

export function Badge({ children, tone = 'neutral', className = '' }) {
  const tones = {
    neutral: 'bg-slate-800/90 text-slate-300 border-slate-700/80',
    cyan: 'bg-cyan-500/12 text-cyan-300 border-cyan-400/30',
    purple: 'bg-purple-500/15 text-purple-300 border-purple-400/35',
    success: 'bg-emerald-500/15 text-emerald-300 border-emerald-400/35',
    warning: 'bg-amber-500/15 text-amber-200 border-amber-400/35',
    error: 'bg-rose-500/15 text-rose-200 border-rose-400/35',
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-medium border ${tones[tone] || tones.neutral} ${className}`}
    >
      {children}
    </span>
  )
}
