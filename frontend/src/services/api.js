export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5001/api/v1').replace(/\/$/, '')

let tokenProvider = () => null
let unauthorizedHandler = () => {}

export class ApiError extends Error {
  constructor(message, { status = 0, code = 'API_ERROR', details = null } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }
}

export function configureApi({ getToken, onUnauthorized } = {}) {
  if (getToken) tokenProvider = getToken
  if (onUnauthorized) unauthorizedHandler = onUnauthorized
}

export async function apiRequest(path, options = {}) {
  const {
    method = 'GET',
    body,
    headers = {},
    auth = true,
    signal,
  } = options
  const requestHeaders = { ...headers }
  const token = tokenProvider()

  if (auth && token) requestHeaders.Authorization = `Bearer ${token}`

  let requestBody = body
  if (body !== undefined && !(body instanceof FormData)) {
    requestHeaders['Content-Type'] = 'application/json'
    requestBody = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: requestHeaders,
      body: requestBody,
      signal,
    })
  } catch (error) {
    throw new ApiError('Backend is not reachable. Start the Habitia API and try again.', {
      code: 'NETWORK_ERROR',
      details: error,
    })
  }

  if (response.status === 204) return { data: null, meta: null, status: response.status }

  const payload = await parsePayload(response)
  if (!response.ok || payload?.success === false) {
    const apiError = payload?.error || {}
    const message = apiError.message || `Request failed with status ${response.status}.`
    const error = new ApiError(message, {
      status: response.status,
      code: apiError.code || 'API_ERROR',
      details: apiError.details || null,
    })
    if (response.status === 401 && auth) unauthorizedHandler(error)
    throw error
  }

  return { data: payload?.data ?? null, meta: payload?.meta ?? null, status: response.status }
}

export async function apiDownload(path, options = {}) {
  const token = tokenProvider()
  const headers = { ...(options.headers || {}) }
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  if (!response.ok) {
    const payload = await parsePayload(response)
    const apiError = payload?.error || {}
    throw new ApiError(apiError.message || `Download failed with status ${response.status}.`, {
      status: response.status,
      code: apiError.code || 'API_ERROR',
      details: apiError.details || null,
    })
  }
  return response.blob()
}

async function parsePayload(response) {
  const text = await response.text()
  if (!text) return null
  try {
    return JSON.parse(text)
  } catch {
    throw new ApiError('Backend returned an unreadable response.', {
      status: response.status,
      code: 'INVALID_JSON',
    })
  }
}
