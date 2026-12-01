import { MetricCount } from '../components/MetricCount'
import { useReducedMotion } from 'framer-motion'
import { useEffect, useState } from 'react'
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { BarChart3, ShieldAlert } from 'lucide-react'
import { StateNotice } from '../components/StateNotice'
import { Card } from '../components/Surface'
import { studioService } from '../services/studioService'

export function BenchmarksPage() {
  const [metric, setMetric] = useState('psnr')
  const reducedMotion = useReducedMotion()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const controller = new AbortController()
    let active = true
    studioService
      .getBenchmarks(controller.signal)
      .then((res) => {
        if (!active) return
        setData(res)
        setLoading(false)
      })
      .catch((err) => {
        if (!active || err?.name === 'AbortError') return
        setError(err?.message || 'Unable to load benchmark data.')
        setLoading(false)
      })
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  return (
    <div className="analysis-sheet space-y-6">
      <div className="space-y-2">

        <h1 className="font-display text-3xl font-bold text-white">Model Performance</h1>
        <p className="text-sm text-slate-400">
          Training & validation MSE curves extracted directly from{' '}
          <span className="font-mono text-slate-300">Autoencoders.ipynb</span> alongside reproducible
          MNIST test-subset noise sweeps.
        </p>
      </div>

      {loading ? <StateNotice variant="loading" title="Loading verified benchmarks…" /> : null}
      {error ? <StateNotice variant="error" title="Benchmarks Unavailable" message={error} /> : null}

      {data ? (
        <>
          <div className="metric-strip grid grid-cols-2 md:grid-cols-4">
            <Card className="p-4">
              <p className="text-xs text-slate-400">Parameters</p>
              <p className="font-mono text-2xl font-bold text-white mt-1">
                <MetricCount value={data.training_config.total_params} />
              </p>
              <p className="text-[11px] text-slate-400 mt-0.5">9 layers · 7×7×8 bottleneck</p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-slate-400">Notebook Test Loss (MSE)</p>
              <p className="font-mono text-2xl font-bold text-cyan-300 mt-1">
                {data.notebook_test_loss_mse.toFixed(6)}
              </p>
              <p className="text-[11px] text-slate-400 mt-0.5">10,000 MNIST test images</p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-slate-400">Training Schedule</p>
              <p className="font-mono text-2xl font-bold text-purple-300 mt-1">
                {data.training_config.epochs} Epochs
              </p>
              <p className="text-[11px] text-slate-400 mt-0.5">
                {data.training_config.optimizer} · batch {data.training_config.batch_size}
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-xs text-slate-400">Sweep Sample Size</p>
              <p className="font-mono text-2xl font-bold text-emerald-300 mt-1">
                <MetricCount value={data.test_benchmark_config.subset_size} />
              </p>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Seeded ({data.test_benchmark_config.base_seed}) MNIST test subset
              </p>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="space-y-3">
              <div className="flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-cyan-300" />
                <h2 className="text-sm font-semibold text-white">
                  Training & Validation Loss (MSE per Epoch)
                </h2>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.training_history}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="epoch" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} width={48} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0f172a',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: '12px' }} />
                    <Line isAnimationActive={!reducedMotion}
                      type="monotone"
                      dataKey="loss"
                      name="Train MSE"
                      stroke="#22d3ee"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line isAnimationActive={!reducedMotion}
                      type="monotone"
                      dataKey="val_loss"
                      name="Validation MSE"
                      stroke="#a855f7"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="space-y-3">
              <div className="flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-purple-300" />
                <h2 className="text-sm font-semibold text-white">
                  Quality across noise levels
                </h2>
              </div>
              <label className="flex items-center gap-3 text-xs text-slate-300">
                Compare noisy and restored digits by
                <select value={metric} onChange={(event) => setMetric(event.target.value)} className="rounded-md border border-slate-600 bg-slate-900 px-2 py-1.5">
                  {['psnr', 'ssim', 'mse', 'mae'].map((key) => <option key={key} value={key}>{key.toUpperCase()}</option>)}
                </select>
              </label>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data.noise_sweep}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="intensity" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                    <YAxis tick={{ fill: '#94a3b8', fontSize: 11 }} width={42} unit={metric === 'psnr' ? ' dB' : undefined} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0f172a',
                        borderColor: '#334155',
                        fontSize: '12px',
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: '12px' }} />
                    <Line isAnimationActive={!reducedMotion}
                      type="monotone"
                      dataKey={`noisy_${metric}`}
                      name="Noisy input"
                      stroke="#94a3b8"
                      strokeWidth={2}
                    />
                    <Line isAnimationActive={!reducedMotion}
                      type="monotone"
                      dataKey={`reconstructed_${metric}`}
                      name="Restored output"
                      stroke="#22d3ee"
                      strokeWidth={2.5}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </Card>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card className="space-y-2.5">
              <h2 className="text-sm font-semibold text-white">Unavailable / Scope Notes</h2>
              <ul className="space-y-1.5 text-xs text-slate-300">
                {data.unavailable_metrics.map((item) => (
                  <li key={item}>• {item}</li>
                ))}
              </ul>
            </Card>

            <Card className="space-y-2.5 border-amber-500/25">
              <div className="flex items-center gap-2 text-amber-300">
                <ShieldAlert className="w-4 h-4" />
                <h2 className="text-sm font-semibold">Documented Model Limitations</h2>
              </div>
              <ul className="space-y-1.5 text-xs text-slate-300">
                {data.limitations.map((item) => (
                  <li key={item}>• {item}</li>
                ))}
              </ul>
            </Card>
          </div>
        </>
      ) : null}
    </div>
  )
}
