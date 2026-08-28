const BASE = '/api/v1'

/** Error carrying the API's structured `{ code, message, detail }` envelope. */
export class ApiError extends Error {
  constructor(message, { code = 'unknown', detail = null, status = 0 } = {}) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.detail = detail
    this.status = status
  }
}

async function request(path, options = {}) {
  let res
  try {
    res = await fetch(`${BASE}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
    })
  } catch {
    throw new ApiError('Не удалось связаться с сервером. Проверьте подключение.', {
      code: 'network_error',
    })
  }

  if (res.status === 204) return null

  let body = null
  try {
    body = await res.json()
  } catch {
    /* keep body null */
  }

  if (!res.ok) {
    const err = body?.error ?? {}
    throw new ApiError(err.message || `Ошибка запроса (${res.status})`, {
      code: err.code || 'http_error',
      detail: err.detail ?? null,
      status: res.status,
    })
  }

  return body
}

export const api = {
  generate: (payload) =>
    request('/generate', { method: 'POST', body: JSON.stringify(payload) }),
  history: () => request('/history'),
  clearHistory: () => request('/history', { method: 'DELETE' }),
}
