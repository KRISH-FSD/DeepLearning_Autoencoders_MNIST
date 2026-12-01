import { MemoryRouter } from 'react-router-dom'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AppRoutes } from '../src/App'
import { studioService } from '../src/services/studioService'

const MOCK_SAMPLES = [
  {
    id: 'mnist_test_3',
    label: '3',
    source: 'mnist_test',
    test_index: 18,
    preview_base64: 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=',
  },
]

describe('Phase 6 Interactive Restoration Studio', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    vi.spyOn(studioService, 'getHealthReady').mockResolvedValue({
      model_loaded: true,
      warmup_completed: true,
      model_name: 'Auto_digit_encoder.h5',
    })
    vi.spyOn(studioService, 'getSamples').mockResolvedValue({ samples: MOCK_SAMPLES })
    vi.spyOn(studioService, 'simulateNoise').mockResolvedValue({
      request_id: 'req_noise',
      original_preview_base64: MOCK_SAMPLES[0].preview_base64,
      preprocessed_base64: MOCK_SAMPLES[0].preview_base64,
      corrupted_base64: MOCK_SAMPLES[0].preview_base64,
      polarity_inverted: false,
      noise_type: 'gaussian',
      intensity: 0.2,
      seed: 42,
      experimental_mode: false,
    })
  })

  it('reconstructs sample via backend and displays comparison slider', async () => {
    const reconSpy = vi.spyOn(studioService, 'reconstruct').mockResolvedValue({
      request_id: 'req_recon_1',
      model_version: 'sha256:ed683906df42',
      input_shape: [28, 28, 1],
      output_shape: [28, 28, 1],
      polarity_inverted: false,
      original_preview_base64: MOCK_SAMPLES[0].preview_base64,
      preprocessed_base64: MOCK_SAMPLES[0].preview_base64,
      corrupted_base64: MOCK_SAMPLES[0].preview_base64,
      reconstructed_base64: MOCK_SAMPLES[0].preview_base64,
      noise_params: { enabled: true, noise_type: 'gaussian', intensity: 0.2, seed: 42, experimental_mode: false },
      timing: { inference_ms: 12.4, total_ms: 19.8 },
      has_clean_reference: true,
      reference_notice: 'Clean reference available.',
      evaluation_metrics: null,
      warnings_and_limitations: [],
    })

    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>
    )

    expect(
      await screen.findByRole('option', { name: /mnist test digit 3/i }, { timeout: 5000 })
    ).toBeInTheDocument()
    fireEvent.click(screen.getByRole('button', { name: /run ai reconstruction/i }))

    await waitFor(() => expect(reconSpy).toHaveBeenCalledTimes(1))
    const slider = await screen.findByRole('slider', {
      name: /before and after reconstruction comparison slider/i,
    })
    expect(slider).toHaveAttribute('aria-valuenow', '50')
    fireEvent.keyDown(slider, { key: 'ArrowRight' })
    expect(slider).toHaveAttribute('aria-valuenow', '55')
    expect(screen.getByText(/inference: 12\.4 ms/i)).toBeInTheDocument()
  })

  it('shows validation error on SVG upload and blank canvas badge when drawing tab open', async () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>
    )

    fireEvent.click(await screen.findByRole('tab', { name: /draw digit/i }, { timeout: 5000 }))
    expect(screen.getByText(/blank canvas/i)).toBeInTheDocument()

    fireEvent.click(screen.getByRole('tab', { name: /upload png\/jpg/i }))
    const fileInput = document.querySelector('input[type="file"]')
    const badFile = new File(['<svg></svg>'], 'bad.svg', { type: 'image/svg+xml' })
    fireEvent.change(fileInput, { target: { files: [badFile] } })

    expect(await screen.findByText(/only png and jpeg images are accepted/i)).toBeInTheDocument()
  })

  it('displays error notice and retry button when reconstruction fails', async () => {
    vi.spyOn(studioService, 'reconstruct').mockRejectedValue(new Error('Model timeout'))

    render(
      <MemoryRouter initialEntries={['/']}>
        <AppRoutes />
      </MemoryRouter>
    )

    fireEvent.click(await screen.findByRole('button', { name: /run ai reconstruction/i }, { timeout: 5000 }))
    expect(await screen.findByText(/model timeout/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument()
  })
})
