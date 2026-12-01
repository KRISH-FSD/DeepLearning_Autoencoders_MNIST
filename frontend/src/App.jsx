import { lazy } from 'react'
import { MotionConfig } from 'framer-motion'
import { BrowserRouter, Link, Route, Routes } from 'react-router-dom'
import { Button } from './components/Button'
import { Card } from './components/Surface'
import { ActiveInputProvider } from './hooks/ActiveInputProvider'
import { StudioLayout } from './layouts/StudioLayout'


import { StudioPage } from './pages/StudioPage'

const IntelligenceLabPage = lazy(() =>
  import('./pages/IntelligenceLabPage').then((m) => ({ default: m.IntelligenceLabPage }))
)
const BenchmarksPage = lazy(() =>
  import('./pages/BenchmarksPage').then((m) => ({ default: m.BenchmarksPage }))
)
function NotFoundPage() {
  return (
    <Card className="max-w-lg mx-auto text-center space-y-4 py-10">
      <h1 className="font-display text-2xl font-bold text-white">Page Not Found</h1>
      <p className="text-sm text-slate-400">
        The requested route does not exist in Reconstruct AI.
      </p>
      <Link to="/">
        <Button>Return to demo</Button>
      </Link>
    </Card>
  )
}

export function AppRoutes() {
  return (
    <ActiveInputProvider>
      <Routes>
        <Route element={<StudioLayout />}>
          <Route path="/" element={<StudioPage />} />
          <Route path="/intelligence-lab" element={<IntelligenceLabPage />} />
          <Route path="/benchmarks" element={<BenchmarksPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </ActiveInputProvider>
  )
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </MotionConfig>
  )
}
