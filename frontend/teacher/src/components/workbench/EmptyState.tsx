export function EmptyState({
  title,
  description,
}: {
  title: string
  description: string
}) {
  return (
    <div className="empty-panel">
      <p className="m-0 text-[16px] font-semibold text-[var(--color-text)]">
        {title}
      </p>
      <p className="mt-2 mb-0 text-[14px]">{description}</p>
    </div>
  )
}
