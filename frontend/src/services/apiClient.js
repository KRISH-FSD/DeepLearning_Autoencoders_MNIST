import { env } from '../config/env'

export class ApiError extends Error {
  constructor(message, { status = 0, code = 'NETWORK_ERROR', details = {}, requestId = null } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
    this.requestId = requestId
  }
}

async function request(path, { method = 'GET', body = null, signal = null, timeoutMs = 15000 } = {}) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(new DOMException('Request timeout', 'TimeoutError')), timeoutMs)

  const onExternalAbort = () => controller.abort(signal?.reason)
  if (signal) {
    if (signal.aborted) {
      clearTimeout(timer)
      throw new DOMException('Aborted', 'AbortError')
    }
    signal.addEventListener('abort', onExternalAbort, { once: true })
  }

  try {
    const response = await fetch(`${env.apiBaseUrl}${path}`, {
      method,
      body,
      signal: controller.signal,
    })

    const contentType = response.headers.get('content-type') || ''
    const isJson = contentType.includes('application/json')
    const payload = isJson ? await response.json() : null

    if (!response.ok) {
      const errObj = payload?.error
      throw new ApiError(
        errObj?.message || `Request failed with status ${response.status}`,
        {
          status: response.status,
          code: errObj?.code || 'HTTP_ERROR',
          details: errObj?.details || {},
          requestId: errObj?.request_id || response.headers.get('X-Request-ID'),
        }
      )
    }

    return payload
  } catch (err) {
    if (err instanceof ApiError || err?.name === 'AbortError') {
      throw err
    }
    if (err?.name === 'TimeoutError') {
      throw new ApiError('The server took too long to respond. Please retry.', {
        code: 'TIMEOUT',
      })
    }
    throw new ApiError('Unable to reach the Reconstruct AI backend server.', {
      code: 'BACKEND_UNREACHABLE',
    })
  } finally {
    clearTimeout(timer)
    if (signal) {
      signal.removeEventListener('abort', onExternalAbort)
    }
  }
}

export const apiClient = {
  get: (path, options = {}) => request(path, { ...options, method: 'GET' }),
  postForm: (path, formData, options = {}) =>
    request(path, { ...options, method: 'POST', body: formData }),
}
