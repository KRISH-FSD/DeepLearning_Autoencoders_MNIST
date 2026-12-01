import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Activity } from 'lucide-react'
import { PixelImage } from '../../components/PixelImage'
import { StateNotice } from '../../components/StateNotice'
import { Badge, Card } from '../../components/Surface'

function MetricRow({ label, noisyVal, reconVal, unit = '' }) {
  return (
    <div className="flex items-center justify-between py-1.5 border-b border-slate-800/70 last:border-b-0 text-xs">
      <span className="text-slate-400">{label}</span>
      <div className="font-mono flex items-center gap-3 tabular-nums">
        <span className="text-slate-400">
          In: {noisyVal}
          {unit}
        </span>
        <span className="text-cyan-300 font-semibold">
          Out: {reconVal}
          {unit}
        </span>
      </div>
    </div>
  )
}

export function EvaluationPanel({ result }) {
  if (!result?.evaluation_metrics) return null

  const ev = result.evaluation_metrics
  const hasRef = ev.has_clean_reference

  return (
    <Card className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-cyan-300" />
          <div>
            <h2 className="text-sm font-semibold text-white">4. Scientific Evaluation & Residual Error</h2>
            <p className="text-xs text-slate-400">
              {hasRef
                ? 'Reference-based quality metrics computed against the clean target digit'
                : 'No clean reference available; only input-to-output delta is measurable'}
            </p>
          </div>
        </div>

        {hasRef && ev.improvement ? (
          <Badge tone={ev.improvement.mse_reduction_pct >= 0 ? 'success' : 'warning'}>
            MSE Change: {ev.improvement.mse_reduction_pct >= 0 ? `-${ev.improvement.mse_reduction_pct}%` : `+${Math.abs(ev.improvement.mse_reduction_pct)}%`} ·{' '}
            PSNR {ev.improvement.psnr_gain_db >= 0 ? `+${ev.improvement.psnr_gain_db}` : ev.improvement.psnr_gain_db} dB
          </Badge>
        ) : (
          <Badge tone="warning">Reference Unavailable</Badge>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-start">
        <div className="md:col-span-5 space-y-3">
          {hasRef ? (
            <div className="rounded-xl bg-slate-950/75 border border-slate-800 p-3.5 space-y-1">
              <p className="text-[11px] font-mono uppercase tracking-wider text-emerald-300 mb-2">
                Quality vs. Clean Ground Truth
              </p>
              <MetricRow
                label="MSE (lower better)"
                noisyVal={ev.noisy_vs_clean.mse.toFixed(4)}
                reconVal={ev.reconstructed_vs_clean.mse.toFixed(4)}
              />
              <MetricRow
                label="MAE (lower better)"
                noisyVal={ev.noisy_vs_clean.mae.toFixed(4)}
                reconVal={ev.reconstructed_vs_clean.mae.toFixed(4)}
              />
              <MetricRow
                label="PSNR (higher better)"
                noisyVal={ev.noisy_vs_clean.psnr.toFixed(2)}
                reconVal={ev.reconstructed_vs_clean.psnr.toFixed(2)}
                unit=" dB"
              />
              <MetricRow
                label="SSIM (higher better)"
                noisyVal={ev.noisy_vs_clean.ssim.toFixed(3)}
                reconVal={ev.reconstructed_vs_clean.ssim.toFixed(3)}
              />
            </div>
          ) : (
            <StateNotice
              variant="warning"
              title="Reference Quality Unavailable"
              message="Ground-truth restoration accuracy cannot be measured for standalone uploads without a clean target."
            />
          )}

          <div className="rounded-xl bg-slate-950/60 border border-slate-800 p-3.5 space-y-1">
            <p className="text-[11px] font-mono uppercase tracking-wider text-slate-400 mb-1">
              Input-to-Output Delta (Not Ground-Truth Quality)
            </p>
            <div className="grid grid-cols-2 gap-2 text-xs font-mono text-slate-300">
              <span>MSE: {ev.input_vs_output_delta.mse.toFixed(4)}</span>
              <span>MAE: {ev.input_vs_output_delta.mae.toFixed(4)}</span>
              <span>PSNR: {ev.input_vs_output_delta.psnr.toFixed(2)} dB</span>
              <span>SSIM: {ev.input_vs_output_delta.ssim.toFixed(3)}</span>
            </div>
          </div>
        </div>

        <div className="md:col-span-3 space-y-2">
          <PixelImage
            src={result.error_heatmap_base64}
            alt="Pixel-level reconstruction residual error heatmap"
            className="aspect-square"
          />
          <p className="text-[11px] text-center text-slate-400">
            Error Heatmap (
            <span className="font-mono text-slate-300">
              {result.heatmap_target === 'reconstructed_vs_clean' ? '|Out − Clean|' : '|Out − Input|'}
            </span>
            )
          </p>
        </div>

        <div className="md:col-span-4 space-y-2">
          <p className="text-xs font-medium text-slate-300">Pixel Error Distribution</p>
          <div className="h-44 w-full rounded-xl bg-slate-950/75 border border-slate-800 p-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ev.error_histogram || []}>
                <XAxis dataKey="range" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <YAxis tick={{ fill: '#94a3b8', fontSize: 10 }} width={32} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#0f172a',
                    borderColor: '#334155',
                    fontSize: '11px',
                  }}
                />
                <Bar dataKey="count" fill="#22d3ee" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </Card>
  )
}
