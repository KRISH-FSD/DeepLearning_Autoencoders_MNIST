import { Suspense, useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { Layers3, Menu, X } from 'lucide-react'
import { APP_ROUTES } from '../config/constants'
import { useHealthStatus } from '../hooks/useHealthStatus'
import { StateNotice } from '../components/StateNotice'
import { Badge } from '../components/Surface'

export function StudioLayout() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const health = useHealthStatus()

  return (
    <div className="min-h-screen flex flex-col bg-[#070b14] text-slate-100 workspace">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:px-4 focus:py-2 focus:rounded-lg focus:bg-cyan-400 focus:text-slate-950 focus:font-semibold"
      >
        Skip to main content
      </a>

      <header className="sticky top-0 z-40 border-b border-slate-800/80 bg-[#070b14]/88 backdrop-blur-md">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <NavLink
            to="/"
            className="flex items-center gap-2.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 rounded-lg px-1"
          >
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-400/25 to-purple-500/30 border border-cyan-400/40 flex items-center justify-center">
              <Layers3 className="w-4 h-4 text-cyan-300" />
            </div>
            <div>
              <span className="font-display font-bold tracking-tight text-white text-base block leading-none">
                Reconstruct AI
              </span>
              <span className="text-[11px] font-mono text-slate-400 tracking-wide">
                Digit restoration
              </span>
            </div>
          </NavLink>

          <nav aria-label="Primary navigation" className="hidden lg:flex items-center gap-1">
            {APP_ROUTES.map((route) => (
              <NavLink
                key={route.path}
                to={route.path}
                end={route.exact}
                className={({ isActive }) =>
                  `px-3 py-1.5 rounded-lg text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                    isActive
                      ? 'bg-slate-800/90 text-cyan-300 border border-cyan-400/25'
                      : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
                  }`
                }
              >
                {route.label}
              </NavLink>
            ))}
          </nav>

          <div className="flex items-center gap-3">
            <div className="hidden sm:block" aria-live="polite">
              {health.loading ? (
                <Badge tone="neutral">Checking Engine…</Badge>
              ) : health.ready ? (
                <Badge tone="success">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                  Engine Ready
                </Badge>
              ) : (
                <Badge tone="warning">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
                  Engine Offline
                </Badge>
              )}
            </div>

            <button
              type="button"
              aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
              aria-expanded={mobileOpen}
              onClick={() => setMobileOpen((prev) => !prev)}
              className="lg:hidden p-2 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800/70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {mobileOpen ? (
          <nav
            aria-label="Mobile navigation"
            className="lg:hidden border-t border-slate-800/80 bg-[#090e1a] px-4 py-3 space-y-1"
          >
            {APP_ROUTES.map((route) => (
              <NavLink
                key={route.path}
                to={route.path}
                end={route.exact}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `block px-3 py-2 rounded-lg text-sm font-medium ${
                    isActive
                      ? 'bg-slate-800 text-cyan-300 border border-cyan-400/25'
                      : 'text-slate-300 hover:text-white hover:bg-slate-800/50'
                  }`
                }
              >
                {route.label}
              </NavLink>
            ))}
          </nav>
        ) : null}
      </header>

      <main id="main-content" className="flex-1 mx-auto w-full max-w-7xl px-4 sm:px-6 lg:px-8 py-8 lg:py-12">
        <Suspense fallback={<StateNotice variant="loading" title="Loading studio module…" />}>
          <Outlet />
        </Suspense>
      </main>

      <footer className="workspace-footer">Reconstruct AI <span>MNIST · 28 × 28 grayscale digits</span></footer>
    </div>
  )
}
