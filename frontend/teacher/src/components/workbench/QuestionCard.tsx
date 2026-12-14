import { Tag } from 'antd'
import type { QuestionItem } from '../../types/question'
import { AuditBadges } from './AuditBadges'
import { ChemMarkdown } from './ChemMarkdown'

const DIFF_COLOR: Record<QuestionItem['difficulty'], string> = {
  easy: 'cyan',
  medium: 'blue',
  hard: 'red',
  competition: 'magenta',
}

export function QuestionCard({ question }: { question: QuestionItem }) {
  const blocked = question.overall_status === 'blocked'

  return (
    <article
      className={`workbench-card mb-3 ${blocked ? '' : 'emphasis'}`}
      style={
        blocked
          ? { borderLeft: '4px solid var(--color-error)' }
          : undefined
      }
    >
      <div className="mb-2 flex flex-wrap items-center gap-2">
        <Tag color={DIFF_COLOR[question.difficulty]}>{question.difficulty}</Tag>
        <span className="text-xs text-[var(--color-text-secondary)]">
          {question.typeLabel} · {question.source}
        </span>
        {blocked ? (
          <span className="audit-chip block">未通过审核 · 不可作标准答案发布</span>
        ) : null}
      </div>
      <ChemMarkdown content={question.content} />
      {question.options?.length ? (
        <ul className="mt-2 list-none space-y-1 pl-0 text-[13px] text-[var(--color-text-secondary)]">
          {question.options.map((o) => (
            <li key={o}>{o}</li>
          ))}
        </ul>
      ) : null}
      <div className="mt-3 flex flex-wrap gap-1">
        {question.knowledge_points.map((kp) => (
          <span key={kp} className="audit-chip pass">
            {kp}
          </span>
        ))}
      </div>
      <div className="mt-3">
        <AuditBadges audits={question.audits} overall={question.overall_status} />
      </div>
      {question.overall_message ? (
        <p className="mt-2 text-xs text-[var(--color-text-muted)]">
          {question.overall_message}
        </p>
      ) : null}
    </article>
  )
}
