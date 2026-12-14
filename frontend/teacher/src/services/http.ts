import { getDemoToken } from './auditApi'

export class ApiError extends Error {
  status: number
  code?: string
  details?: unknown

  constructor(message: string, status: number, code?: string, details?: unknown) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }
}

export function authHeaders(json = true): HeadersInit {
  const token = getDemoToken()
  const headers: Record<string, string> = {}
  if (json) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`
  return headers
}

export function requireToken(): string {
  const token = getDemoToken()
  if (!token) {
    throw new ApiError('未配置登录 token（VITE_DEMO_TOKEN / chemai_demo_token）', 401)
  }
  return token
}

export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  requireToken()
  const res = await fetch(path, {
    ...init,
    headers: {
      ...authHeaders(!(init.body instanceof FormData)),
      ...(init.headers || {}),
    },
  })
  if (res.status === 204) return undefined as T
  const text = await res.text()
  let body: unknown = null
  if (text) {
    try {
      body = JSON.parse(text)
    } catch {
      body = text
    }
  }
  if (!res.ok) {
    const detail = (body as { detail?: unknown })?.detail
    let code: string | undefined
    let message = `请求失败 (${res.status})`
    if (typeof detail === 'string') {
      message = detail
    } else if (detail && typeof detail === 'object') {
      const d = detail as { code?: string; message?: string }
      code = d.code
      message = d.message || code || message
    }
    throw new ApiError(message, res.status, code, detail)
  }
  return body as T
}
