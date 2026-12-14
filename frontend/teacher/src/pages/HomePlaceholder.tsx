import { Link } from 'react-router-dom'

export function HomePlaceholder() {
  return (
    <div className="workbench-card max-w-xl">
      <h1
        className="m-0 text-[22px] font-bold"
        style={{ color: 'var(--color-oxford)' }}
      >
        AI 教研助手
      </h1>
      <p className="mt-3 text-[14px] text-[var(--color-text-secondary)]">
        Agent 对话主面板将在后续 change 落地。当前可进入考试工作台验收 Academic Catalyst
        与出题交互壳。
      </p>
      <Link
        to="/exam-workbench"
        className="mt-4 inline-block rounded-[8px] px-4 py-2 text-white no-underline"
        style={{ background: 'var(--color-oxford)' }}
      >
        打开考试工作台
      </Link>
    </div>
  )
}
