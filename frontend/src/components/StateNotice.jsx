import { AlertCircle, CheckCircle2, Info, Loader2 } from 'lucide-react'
import { Button } from './Button'

export function StateNotice({
  variant = 'info',
  title,
  message,
  actionLabel,
  onAction,
  className = '',
}) {
  const styles = {
    info: {
      wrap: 'bg-slate-900/80 border-slate-700/80 text-slate-200',
      icon: <Info className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />,
    },
    loading: {
      wrap: 'bg-cyan-950/30 border-cyan-500/30 text-cyan-100',
      icon: <Loader2 className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5 animate-spin" />,
    },
    success: {
      wrap: 'bg-emerald-950/30 border-emerald-500/30 text-emerald-100',
      icon: <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />,
    },
    warning: {
      wrap: 'bg-amber-950/30 border-amber-500/35 text-amber-100',
      icon: <AlertCircle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />,
    },
    error: {
      wrap: 'bg-rose-950/35 border-rose-500/40 text-rose-100',
      icon: <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />,
    },
  }

  const cfg = styles[variant] || styles.info

  return (
    <div
      role={variant === 'error' ? 'alert' : 'status'}
      className={`flex items-start justify-between gap-3 rounded-xl border p-3.5 text-sm ${cfg.wrap} ${className}`}
    >
      <div className="flex items-start gap-2.5">
        {cfg.icon}
        <div className="space-y-0.5">
          {title ? <p className="font-semibold leading-snug">{title}</p> : null}
          {message ? <p className="text-xs opacity-90 leading-relaxed">{message}</p> : null}
        </div>
      </div>
      {actionLabel && onAction ? (
        <Button variant="secondary" size="sm" onClick={onAction} className="shrink-0">
          {actionLabel}
        </Button>
      ) : null}
    </div>
  )
}
