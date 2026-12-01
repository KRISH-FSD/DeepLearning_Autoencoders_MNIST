import { MemoryRouter } from 'react-router-dom'
import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { AppRoutes } from '../src/App'
import { studioService } from '../src/services/studioService'

describe('Phase 5 Frontend Foundation & Routing', () => {
  it('renders homepage with entry points and model limitations', async () => {
    vi.spyOn(studioService, 'getHealthReady').mockResolvedValue({
      model_loaded: true,
      warmup_completed: true,
      model_name: 'Auto_digit_encoder.h5',
    })

    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>
    )

    expect(await screen.findByRole('heading', { name: /restore a handwritten digit/i })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Model Performance' })).toHaveAttribute('href', '/benchmarks')
    expect(await screen.findByText(/engine ready/i)).toBeInTheDocument()
  })

  it.each([
    ['/intelligence-lab', /what happens in a conversation/i],
    ['/benchmarks', /model performance/i],
    ['/unknown-route-check', /page not found/i],
  ])('renders route %s', async (path, headingRegex) => {
    vi.spyOn(studioService, 'getHealthReady').mockRejectedValue(new Error('offline'))
    render(
      <MemoryRouter initialEntries={[path]}>
        <AppRoutes />
      </MemoryRouter>
    )
    expect(await screen.findByRole('heading', { name: headingRegex })).toBeInTheDocument()
    expect(await screen.findByText(/engine offline/i)).toBeInTheDocument()
  })
})
