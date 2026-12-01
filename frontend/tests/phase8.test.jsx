import { MemoryRouter } from 'react-router-dom'
import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AppRoutes } from '../src/App'
import { EvaluationPanel } from '../src/features/analytics/EvaluationPanel'
import { studioService } from '../src/services/studioService'

const TINY_PNG =
  'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='

describe('Phase 8 Evaluation & Benchmarks', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('distinguishes clean-reference metrics from missing-reference uploads', () => {
    const { rerender } = render(
      <EvaluationPanel
        result={{
          error_heatmap_base64: TINY_PNG,
          heatmap_target: 'reconstructed_vs_clean',
          evaluation_metrics: {
            has_clean_reference: true,
            noisy_vs_clean: { mse: 0.04, mae: 0.12, psnr: 14.0, ssim: 0.55, exact_match: false },
            reconstructed_vs_clean: { mse: 0.004, mae: 0.03, psnr: 24.0, ssim: 0.92, exact_match: false },
            improvement: { mse_delta: -0.036, mse_reduction_pct: 90.0, psnr_gain_db: 10.0, ssim_gain: 0.37 },
            input_vs_output_delta: { mse: 0.03, mae: 0.1, psnr: 15.2, ssim: 0.6, exact_match: false },
            histogram_target: 'reconstructed_vs_clean',
            error_histogram: [{ range: '0.00-0.12', count: 700 }],
          },
        }}
      />
    )
    expect(screen.getByText(/quality vs\. clean ground truth/i)).toBeInTheDocument()
    expect(screen.getByText(/mse change: -90%/i)).toBeInTheDocument()

    rerender(
      <EvaluationPanel
        result={{
          error_heatmap_base64: TINY_PNG,
          heatmap_target: 'input_vs_output_delta',
          evaluation_metrics: {
            has_clean_reference: false,
            noisy_vs_clean: null,
            reconstructed_vs_clean: null,
            improvement: null,
            input_vs_output_delta: { mse: 0.03, mae: 0.1, psnr: 15.2, ssim: 0.6, exact_match: false },
            histogram_target: 'input_vs_output_delta',
            error_histogram: [{ range: '0.00-0.12', count: 700 }],
          },
        }}
      />
    )
    expect(screen.getByText(/reference quality unavailable/i)).toBeInTheDocument()
    expect(screen.queryByText(/quality vs\. clean ground truth/i)).not.toBeInTheDocument()
  })

  it('renders verified benchmark page from backend artifact', async () => {
    vi.spyOn(studioService, 'getHealthReady').mockResolvedValue({
      model_loaded: true,
      warmup_completed: true,
      model_name: 'Auto_digit_encoder.h5',
    })
    vi.spyOn(studioService, 'getBenchmarks').mockResolvedValue({
      model_name: 'Auto_digit_encoder.h5',
      model_version: 'sha256:ed683906df42',
      checksum_sha256: 'ed683906df42',
      dataset: 'MNIST',
      training_config: { optimizer: 'Adam', loss_function: 'mean_squared_error', epochs: 20, batch_size: 32, total_params: 5841 },
      notebook_test_loss_mse: 0.004247,
      training_history: [{ epoch: 1, loss: 0.0106, val_loss: 0.0069 }],
      test_benchmark_config: { subset_size: 500, source: 'mnist_test[:500]', base_seed: 42 },
      noise_sweep: [{ intensity: 0.2, noisy_mse: 0.03, reconstructed_mse: 0.004, noisy_mae: 0.1, reconstructed_mae: 0.03, noisy_psnr: 15.2, reconstructed_psnr: 23.8, noisy_ssim: 0.6, reconstructed_ssim: 0.91 }],
      unavailable_metrics: ['Original notebook PSNR per epoch unavailable'],
      limitations: ['MNIST 28x28 digits only'],
    })

    render(
      <MemoryRouter initialEntries={['/benchmarks']}>
        <AppRoutes />
      </MemoryRouter>
    )

    expect(await screen.findByText(/0\.004247/)).toBeInTheDocument()
    expect(screen.getByText(/mnist 28x28 digits only/i)).toBeInTheDocument()
  })
})
