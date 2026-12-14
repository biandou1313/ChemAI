import type {
  DimensionKey,
  DimensionResult,
  DimensionStatus,
  OverallStatus,
} from '../../types/question'

const DIMS: { key: DimensionKey; label: string }[] = [
  { key: 'coefficient_audit', label: '配平' },
  { key: 'condition_audit', label: '条件' },
  { key: 'product_audit', label: '产物' },
  { key: 'structure_audit', label: '结构' },
]

function chipClass(status: DimensionStatus): string {
  if (status === 'blocked' || status === 'failed') return 'audit-chip block'
  if (status === 'warning') return 'audit-chip warn'
  return 'audit-chip pass'
}

function mark(status: DimensionStatus): string {
  if (status === 'blocked' || status === 'failed') return '✗'
  if (status === 'warning') return '⚠'
  return '✓'
}

export function AuditBadges({
  audits,
  overall,
}: {
  audits: Record<DimensionKey, DimensionResult>
  overall: OverallStatus
}) {
  return (
    <div className="flex flex-wrap items-center gap-1">
      {DIMS.map((d) => {
        const status = audits[d.key]?.status ?? 'passed'
        return (
          <span key={d.key} className={chipClass(status)} title={audits[d.key]?.message}>
            {d.label}:{mark(status)}
          </span>
        )
      })}
      <span className={chipClass(overall === 'blocked' ? 'blocked' : 'passed')}>
        Overall:{overall === 'blocked' ? '阻断' : '通过'}
      </span>
    </div>
  )
}
