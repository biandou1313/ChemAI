import {
  Alert,
  Button,
  Input,
  InputNumber,
  Modal,
  Select,
  Space,
  Spin,
  message,
} from 'antd'
import { useCallback, useEffect, useState } from 'react'
import { formatApiError } from '../../services/apiErrors'
import {
  attachQuestions,
  createExam,
  deleteExam,
  listExamQuestions,
  listExams,
  publishExam,
  type ExamDto,
  type ExamQuestionDto,
} from '../../services/examApi'
import { listExamSets, type QuestionSetDto } from '../../services/examBankApi'
import { EmptyState } from './EmptyState'

function statusChipClass(status: string): string {
  if (status === 'Published') return 'status-chip published'
  if (status === 'Draft') return 'status-chip draft'
  return 'status-chip other'
}

export function ExamsTab() {
  const [exams, setExams] = useState<ExamDto[]>([])
  const [sets, setSets] = useState<QuestionSetDto[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [title, setTitle] = useState('')
  const [classId, setClassId] = useState<number | null>(1)
  const [manageExam, setManageExam] = useState<ExamDto | null>(null)
  const [examQs, setExamQs] = useState<ExamQuestionDto[]>([])
  const [attachSetId, setAttachSetId] = useState<number | undefined>()
  const [manageLoading, setManageLoading] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [examItems, setItems] = await Promise.all([listExams(), listExamSets()])
      setExams(examItems)
      setSets(setItems)
    } catch (e) {
      setError(formatApiError(e))
      setExams([])
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const openManage = async (exam: ExamDto) => {
    setManageExam(exam)
    setManageLoading(true)
    try {
      setExamQs(await listExamQuestions(exam.id))
    } catch (e) {
      message.error(formatApiError(e))
      setExamQs([])
    } finally {
      setManageLoading(false)
    }
  }

  const onCreate = async () => {
    if (!title.trim() || classId == null) {
      message.warning('请填写考试名称与班级 ID')
      return
    }
    try {
      const exam = await createExam({ class_id: classId, title: title.trim() })
      setTitle('')
      message.success('已创建草稿考试')
      await load()
      void openManage(exam)
    } catch (e) {
      message.error(formatApiError(e))
    }
  }

  const onPublish = (exam: ExamDto) => {
    Modal.confirm({
      title: '发布考试？',
      content:
        '发布前服务端会检查：至少一题，且每题 audit 为可发布态（pending/blocked 会失败）。发布后不可再改题单。',
      okText: '发布',
      onOk: async () => {
        try {
          await publishExam(exam.id)
          message.success('已发布')
          await load()
          if (manageExam?.id === exam.id) {
            const refreshed = (await listExams()).find((e) => e.id === exam.id)
            if (refreshed) setManageExam(refreshed)
          }
        } catch (e) {
          message.error(formatApiError(e))
        }
      },
    })
  }

  const onDelete = (exam: ExamDto) => {
    if (exam.status !== 'Draft') {
      message.warning('仅草稿可删除')
      return
    }
    Modal.confirm({
      title: '删除草稿考试？',
      content: '将解除题目与考试的关联，题目行保留。',
      okButtonProps: { danger: true },
      onOk: async () => {
        try {
          await deleteExam(exam.id)
          message.success('已删除草稿')
          if (manageExam?.id === exam.id) setManageExam(null)
          await load()
        } catch (e) {
          message.error(formatApiError(e))
        }
      },
    })
  }

  const onAttachSet = async () => {
    if (!manageExam || manageExam.status !== 'Draft' || attachSetId == null) return
    try {
      const attached = await attachQuestions(manageExam.id, { set_id: attachSetId })
      message.success(`已挂题 ${attached.length} 道`)
      setExamQs(await listExamQuestions(manageExam.id))
      await load()
    } catch (e) {
      message.error(formatApiError(e))
    }
  }

  if (loading) {
    return (
      <div className="empty-panel">
        <Spin />
        <p className="mt-3 mb-0">加载考试列表…</p>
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
            <Button size="small" onClick={() => void load()}>
              重试
            </Button>
          }
        />
      ) : null}

      <div className="workbench-card mb-4">
        <div className="mb-2 text-[13px] font-semibold" style={{ color: 'var(--color-oxford)' }}>
          创建草稿考试
        </div>
        <div className="flex flex-wrap gap-2">
          <Input
            className="min-w-[200px] flex-1"
            placeholder="考试名称"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <InputNumber
            className="w-[120px]"
            min={1}
            placeholder="班级 ID"
            value={classId}
            onChange={(v) => setClassId(typeof v === 'number' ? v : null)}
          />
          <Button type="primary" onClick={() => void onCreate()}>
            创建
          </Button>
        </div>
        <p className="mt-2 mb-0 text-[12px] text-[var(--color-text-muted)]">
          班级目录 API 未接：请填写本校已有 class_id（演示环境常用 1）。
        </p>
      </div>

      {exams.length === 0 ? (
        <EmptyState
          title="暂无考试"
          description="填写名称与班级 ID 后创建草稿，再从题库挂题并发布。"
        />
      ) : (
        <div className="grid gap-3">
          {exams.map((exam) => (
            <div
              key={exam.id}
              className="workbench-card flex flex-wrap items-start justify-between gap-3"
            >
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-[16px] font-semibold">{exam.title}</span>
                  <span className={statusChipClass(exam.status)}>{exam.status}</span>
                </div>
                <div className="mt-1 text-[12px] text-[var(--color-text-secondary)]">
                  #{exam.id} · class {exam.class_id}
                  {exam.status === 'Published'
                    ? ` · ${exam.question_count} 题 · 名单 ${exam.participant_count}`
                    : ''}
                </div>
              </div>
              <Space wrap>
                <Button onClick={() => void openManage(exam)}>管理题目</Button>
                {exam.status === 'Draft' ? (
                  <>
                    <Button type="primary" onClick={() => onPublish(exam)}>
                      发布
                    </Button>
                    <Button danger onClick={() => onDelete(exam)}>
                      删除
                    </Button>
                  </>
                ) : null}
              </Space>
            </div>
          ))}
        </div>
      )}

      <Modal
        title={manageExam ? `管理：${manageExam.title}` : '管理考试'}
        open={Boolean(manageExam)}
        onCancel={() => setManageExam(null)}
        footer={null}
        width={640}
        destroyOnHidden
      >
        {manageExam ? (
          <div>
            <div className="mb-3">
              <span className={statusChipClass(manageExam.status)}>{manageExam.status}</span>
              {manageExam.status !== 'Draft' ? (
                <p className="mt-2 text-[13px] text-[var(--color-text-secondary)]">
                  已发布考试题单已冻结，不可加减题。
                </p>
              ) : null}
            </div>
            {manageExam.status === 'Draft' ? (
              <div className="mb-4 flex flex-wrap gap-2">
                <Select
                  className="min-w-[200px] flex-1"
                  placeholder="从题库集挂题"
                  options={sets.map((s) => ({
                    value: s.id,
                    label: `${s.name}${s.is_system_preset ? '（预设）' : ''}`,
                  }))}
                  value={attachSetId}
                  onChange={setAttachSetId}
                  allowClear
                />
                <Button type="primary" onClick={() => void onAttachSet()}>
                  挂到本考试
                </Button>
              </div>
            ) : null}
            {manageLoading ? (
              <Spin />
            ) : examQs.length === 0 ? (
              <EmptyState
                title="尚未挂题"
                description="选择题库集挂到本草稿；题目须先通过审核才能发布。"
              />
            ) : (
              <ul className="m-0 list-none space-y-2 p-0">
                {examQs.map((q) => (
                  <li
                    key={q.id}
                    className="rounded-[8px] border border-[var(--color-border)] px-3 py-2 text-[13px]"
                  >
                    <span className="text-[var(--color-text-muted)]">#{q.id}</span>{' '}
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
                    <div className="mt-1 whitespace-pre-wrap">{q.stem}</div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        ) : null}
      </Modal>
    </div>
  )
}
