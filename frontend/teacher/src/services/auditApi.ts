import type { DimensionKey, DimensionResult, OverallStatus } from '../types/question'

export interface AuditReportDto {
  equation?: string
  overall_status: OverallStatus
  overall_message?: string
  coefficient_audit?: DimensionResult
  condition_audit?: DimensionResult
  product_audit?: DimensionResult
  structure_audit?: DimensionResult
}

const DEMO_TOKEN_KEY = 'chemai_demo_token'

/** Demo JWT from env or localStorage. No login page in this slice. */
export function getDemoToken(): string | null {
  const fromEnv = import.meta.env.VITE_DEMO_TOKEN as string | undefined
  if (fromEnv && fromEnv.trim()) return fromEnv.trim()
  try {
    const stored = localStorage.getItem(DEMO_TOKEN_KEY)
    return stored && stored.trim() ? stored.trim() : null
  } catch {
    return null
  }
}

export function setDemoToken(token: string | null): void {
  try {
    if (!token) localStorage.removeItem(DEMO_TOKEN_KEY)
    else localStorage.setItem(DEMO_TOKEN_KEY, token)
  } catch {
    /* ignore */
  }
}

export async function auditEquation(
  equation: string,
): Promise<AuditReportDto | null> {
  const token = getDemoToken()
  if (!token) return null

  const res = await fetch('/api/question/audit', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ equation }),
  })
  if (!res.ok) {
    throw new Error(`审核请求失败 (${res.status})`)
  }
  return (await res.json()) as AuditReportDto
}

export function reportToAudits(
  report: AuditReportDto,
): Record<DimensionKey, DimensionResult> {
  const fallback: DimensionResult = { status: 'passed' }
  return {
    coefficient_audit: report.coefficient_audit ?? fallback,
    condition_audit: report.condition_audit ?? fallback,
    product_audit: report.product_audit ?? fallback,
    structure_audit: report.structure_audit ?? fallback,
  }
}
