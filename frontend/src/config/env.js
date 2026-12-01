const configuredUrl = import.meta.env.VITE_API_BASE_URL?.trim()

if (import.meta.env.PROD && !configuredUrl) {
  console.error('VITE_API_BASE_URL is not configured for production build.')
}

export const env = {
  apiBaseUrl: configuredUrl || (import.meta.env.DEV ? 'http://localhost:8000/api/v1' : '/api/v1'),
}
