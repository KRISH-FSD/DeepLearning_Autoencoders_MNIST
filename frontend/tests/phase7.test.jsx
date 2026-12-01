import { MemoryRouter } from 'react-router-dom'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { AppRoutes } from '../src/App'
import { studioService } from '../src/services/studioService'

const TINY_PNG =
  'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII='

const MOCK_MODEL_INFO = {
  model_name: 'Auto_digit_encoder.h5',
  model_version: 'sha256:ed683906df42',
  checksum_sha256: 'ed683906df42',
  framework: 'TensorFlow/Keras 3.12.4',
  total_params: 5841,
  trainable_params: 5841,
  input_shape: [28, 28, 1],
  output_shape: [28, 28, 1],
  bottleneck_layer: 'max_pooling2d_3',
  bottleneck_shape: [7, 7, 8],
  layers: [
    {
      index: 0,
      name: 'conv2d_5',
      type: 'Conv2D',
      stage: 'encoder',
      output_shape: [28, 28, 32],
      params: 320,
      description: 'Initial conv layer.',
    },
    {
      index: 3,
      name: 'max_pooling2d_3',
      type: 'MaxPooling2D',
      stage: 'bottleneck',
      output_shape: [7, 7, 8],
      params: 0,
      description: 'Bottleneck layer.',
    },
  ],
}

describe('Phase 7 AI Intelligence Lab', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    vi.spyOn(studioService, 'getHealthReady').mockResolvedValue({
      model_loaded: true,
      warmup_completed: true,
      model_name: 'Auto_digit_encoder.h5',
    })
    vi.spyOn(studioService, 'getModelInfo').mockResolvedValue(MOCK_MODEL_INFO)
  })

  it('loads verified architecture and fetches real activations on layer click', async () => {
    const actSpy = vi.spyOn(studioService, 'extractActivations').mockResolvedValue({
      request_id: 'req_act_1',
      model_version: 'sha256:ed683906df42',
      input_preview_base64: TINY_PNG,
      layer_name: 'max_pooling2d_3',
      layer_type: 'MaxPooling2D',
      stage: 'bottleneck',
      output_shape: [7, 7, 8],
      channel_count: 8,
      returned_channels: 8,
      truncated: false,
      extraction_ms: 4.2,
      channels: [{ index: 0, min: 0, max: 1.1, mean: 0.25, sparsity: 0.5, map_base64: TINY_PNG }],
    })

    render(
      <MemoryRouter initialEntries={['/intelligence-lab']}>
        <AppRoutes />
      </MemoryRouter>
    )

    expect(await screen.findByText(/verified autoencoder layer graph/i)).toBeInTheDocument()
    await waitFor(() => expect(actSpy).toHaveBeenCalledTimes(1))

    fireEvent.click(screen.getByRole('option', { name: /conv2d_5/i }))
    await waitFor(() => expect(actSpy).toHaveBeenCalledTimes(2))
  })
})
