import { apiClient } from './apiClient'

export const studioService = {
  getHealthReady: (signal) => apiClient.get('/health/ready', { signal }),
  getModelInfo: (signal) => apiClient.get('/model-info', { signal }),
  getSamples: (signal) => apiClient.get('/samples', { signal }),
  getBenchmarks: (signal) => apiClient.get('/benchmarks', { signal }),
  simulateNoise: (formData, signal) => apiClient.postForm('/noise', formData, { signal }),
  reconstruct: (formData, signal) => apiClient.postForm('/reconstruct', formData, { signal }),
  extractActivations: (formData, signal) => apiClient.postForm('/activations', formData, { signal }),
}
