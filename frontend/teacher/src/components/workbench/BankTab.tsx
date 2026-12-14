import { Alert, Button, Input, Modal, Space, Spin, message } from 'antd'
import { useCallback, useEffect, useState } from 'react'
import { formatApiError } from '../../services/apiErrors'
import {
  createExamSet,
  deleteExamSet,
  importQuestions,
  listExamSets,
  listSetQuestions,
  unlinkQuestion,
  type QuestionSetDto,
  type SetQuestionDto,
} from '../../services/examBankApi'
import { createQuestion } from '../../services/questionApi'
import { EmptyState } from './EmptyState'

export function BankTab() {
  const [sets, setSets] = useState<QuestionSetDto[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [members, setMembers] = useState<SetQuestionDto[]>([])
  const [loading, setLoading] = useState(true)
  const [membersLoading, setMembersLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [newName, setNewName] = useState('')
  const [importIds, setImportIds] = useState('')
  const [creatingStem, setCreatingStem] = useState('')

  const loadSets = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const items = await listExamSets()
      setSets(items)
      if (selectedId != null && !items.some((s) => s.id === selectedId)) {
        setSelectedId(null)
        setMembers([])
      }
    } catch (e) {
      setError(formatApiError(e))
      setSets([])
    } finally {
      setLoading(false)
    }
  }, [selectedId])

  const loadMembers = useCallback(async (setId: number) => {
    setMembersLoading(true)
    setError(null)
    try {
      setMembers(await listSetQuestions(setId))
    } catch (e) {
      setError(formatApiError(e))
      setMembers([])
    } finally {
      setMembersLoading(false)
    }
  }, [])

  useEffect(() => {
    void loadSets()
  }, [loadSets])

  useEffect(() => {
    if (selectedId != null) void loadMembers(selectedId)
  }, [selectedId, loadMembers])

  const selected = sets.find((s) => s.id === selectedId) ?? null

  const onCreate = async () => {
    if (!newName.trim()) {
      message.warning('请输入题库名称')
      return
    }
    try {
      const created = await createExamSet({ name: newName.trim() })
      setNewName('')
      message.success('已创建题库集')
      await loadSets()
      setSelectedId(created.id)
    } catch (e) {
      message.error(formatApiError(e))
    }
  }

  const onDelete = () => {
    if (!selected || selected.is_system_preset) return
    Modal.confirm({
      title: '删除题库集？',
      content: '仅删除文件夹与成员关系，题目本身会保留。',
      okText: '删除',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await deleteExamSet(selected.id)
          message.success('已删除题库集（题目仍保留）')
          setSelectedId(null)
          setMembers([])
          await loadSets()
        } catch (e) {
          message.error(formatApiError(e))
        }
      },
    })
  }

  const onImport = async () => {
    if (selectedId == null) return
    const ids = importIds
      .split(/[,，\s]+/)
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => Number(s))
      .filter((n) => Number.isFinite(n) && n > 0)
    if (!ids.length) {
      message.warning('请输入题目 ID（逗号或空格分隔）')
      return
    }
    try {
      const imported = await importQuestions(selectedId, ids)
      message.success(imported.length ? `已导入 ${imported.length} 题` : '题目已在集中（幂等）')
      setImportIds('')
      await loadMembers(selectedId)
    } catch (e) {
      message.error(formatApiError(e))
    }
  }

  const onCreateAndImport = async () => {
    if (selectedId == null) return
    if (!creatingStem.trim()) {
      message.warning('请填写题干')
      return
    }
    try {
      const q = await createQuestion({
        stem: creatingStem.trim(),
        source: 'manual',
      })
      await importQuestions(selectedId, [q.id])
      setCreatingStem('')
      message.success(`已建题 #${q.id} 并加入本题库（audit 仍为 pending，发布前需审核）`)
      await loadMembers(selectedId)
    } catch (e) {
      message.error(formatApiError(e))
    }
  }

  const onUnlink = (qid: number) => {
    if (selectedId == null) return
    Modal.confirm({
      title: '从本题库移除？',
      content: '仅解除集内关联，不删除题目。',
      onOk: async () => {
        try {
          await unlinkQuestion(selectedId, qid)
          message.success('已从本题库移除')
          await loadMembers(selectedId)
        } catch (e) {
          message.error(formatApiError(e))
        }
      },
    })
  }

  if (loading) {
    return (
      <div className="empty-panel">
        <Spin />
        <p className="mt-3 mb-0">加载题库…</p>
      </div>
    )
  }

  return (
    <div>
      {error ? (
        <Alert
          className="mb-3"
          type="error"
          showIcon
          message={error}
          action={
            <Button size="small" onClick={() => void loadSets()}>
              重试
            </Button>
          }
        />
      ) : null}

      <div className="grid gap-4 md:grid-cols-[240px_1fr]">
        <div className="workbench-card">
          <div className="mb-3 text-[13px] font-semibold" style={{ color: 'var(--color-oxford)' }}>
            题库文件夹
          </div>
          <Space.Compact className="mb-3 w-full">
            <Input
              placeholder="新建题库名称"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              onPressEnter={() => void onCreate()}
            />
            <Button type="primary" onClick={() => void onCreate()}>
              新建
            </Button>
          </Space.Compact>
          {sets.length === 0 ? (
            <EmptyState
              title="还没有题库"
              description="输入名称后点击「新建」，或等待系统预设同步。"
            />
          ) : (
            <ul className="m-0 list-none p-0">
              {sets.map((s) => (
                <li key={s.id} className="mb-1">
                  <button
                    type="button"
                    className={`w-full rounded-[8px] border px-3 py-2 text-left text-[13px] ${
                      selectedId === s.id
                        ? 'border-[var(--color-oxford)] bg-[var(--color-surface-muted)]'
                        : 'border-[var(--color-border)] bg-white'
                    }`}
                    onClick={() => setSelectedId(s.id)}
                  >
                    <span className="font-medium">{s.name}</span>
                    {s.is_system_preset ? (
                      <span className="status-chip draft ml-2">预设</span>
                    ) : null}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="workbench-card">
          {!selected ? (
            <EmptyState
              title="未选择题库"
              description="请在左侧选择或新建题库文件夹，然后导入或新建题目。"
            />
          ) : (
            <>
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="text-[15px] font-semibold">{selected.name}</div>
                  <div className="text-[12px] text-[var(--color-text-secondary)]">
                    #{selected.id}
                    {selected.is_system_preset ? ' · 系统预设（只读）' : ''}
                  </div>
                </div>
                {!selected.is_system_preset ? (
                  <Button danger onClick={onDelete}>
                    删除题库集
                  </Button>
                ) : null}
              </div>

              {!selected.is_system_preset ? (
                <div className="mb-4 space-y-2 rounded-[8px] border border-[var(--color-border)] p-3">
                  <div className="text-[13px] font-semibold">导入已有题目 ID</div>
                  <Space.Compact className="w-full">
                    <Input
                      placeholder="例如 1,2,3"
                      value={importIds}
                      onChange={(e) => setImportIds(e.target.value)}
                    />
                    <Button onClick={() => void onImport()}>导入</Button>
                  </Space.Compact>
                  <div className="text-[13px] font-semibold">或快速建题并加入</div>
                  <Input.TextArea
                    rows={2}
                    placeholder="题干"
                    value={creatingStem}
                    onChange={(e) => setCreatingStem(e.target.value)}
                  />
                  <Button type="primary" onClick={() => void onCreateAndImport()}>
                    建题并加入本题库
                  </Button>
                </div>
              ) : null}

              {membersLoading ? (
                <Spin />
              ) : members.length === 0 ? (
                <EmptyState
                  title="本题库暂无题目"
                  description="导入题目 ID，或在上方快速建题；也可在出题工作台建题后填写 ID 导入。"
                />
              ) : (
                <div className="grid gap-2">
                  {members.map((q) => (
                    <div
                      key={q.id}
                      className="flex flex-wrap items-start justify-between gap-2 rounded-[8px] border border-[var(--color-border)] p-3"
                    >
                      <div className="min-w-0 flex-1">
                        <div className="text-[12px] text-[var(--color-text-muted)]">
                          #{q.id} · {q.difficulty} · audit:{' '}
                          <span
                            className={
                              q.audit_status === 'passed'
                                ? 'audit-chip pass'
                                : q.audit_status === 'blocked'
                                  ? 'audit-chip block'
                                  : 'status-chip draft'
                            }
                          >
                            {q.audit_status}
                          </span>
                        </div>
                        <div className="mt-1 text-[14px] whitespace-pre-wrap">{q.stem}</div>
                      </div>
                      {!selected.is_system_preset ? (
                        <Button size="small" onClick={() => onUnlink(q.id)}>
                          移除
                        </Button>
                      ) : null}
                    </div>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
