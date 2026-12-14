import {
  Alert,
  Button,
  Checkbox,
  Input,
  InputNumber,
  Select,
  Space,
  Tabs,
  message,
} from 'antd'
import { useCallback, useMemo, useState } from 'react'
import { EmptyState } from '../components/workbench/EmptyState'
import { QuestionCard } from '../components/workbench/QuestionCard'
import {
  FIXTURE_QUESTIONS,
  KP_OPTIONS,
  QUESTION_TYPES,
} from '../data/fixtures'
import {
  auditEquation,
  getDemoToken,
  reportToAudits,
} from '../services/auditApi'
import type {
  QuestionItem,
  SourceMode,
  WorkbenchTabKey,
} from '../types/question'

const DIFFICULTIES = [
  { value: 'easy', label: 'easy' },
  { value: 'medium', label: 'medium' },
  { value: 'hard', label: 'hard' },
  { value: 'competition', label: 'competition' },
]

function newId(): string {
  return `q-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`
}

export function ExamWorkbenchPage() {
  const [tab, setTab] = useState<WorkbenchTabKey>('workbench')
  const [mode, setMode] = useState<SourceMode>('ai')
  const [questions, setQuestions] = useState<QuestionItem[]>([])
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [typeCounts, setTypeCounts] = useState<Record<string, number>>(() =>
    Object.fromEntries(QUESTION_TYPES.map((t) => [t.key, t.defaultCount])),
  )
  const [activeTypes, setActiveTypes] = useState<Set<string>>(
    () => new Set(QUESTION_TYPES.filter((t) => t.defaultCount > 0).map((t) => t.key)),
  )
  const [difficulty, setDifficulty] =
    useState<QuestionItem['difficulty']>('medium')
  const [kps, setKps] = useState<string[]>(['化学方程式配平'])
  const [useVariant, setUseVariant] = useState(false)
  const [folder, setFolder] = useState<string | undefined>(undefined)

  const [mqContent, setMqContent] = useState('')
  const [mqAnswer, setMqAnswer] = useState('')
  const [mqDiff, setMqDiff] =
    useState<QuestionItem['difficulty']>('medium')
  const [mqKps, setMqKps] = useState<string[]>([])

  const demoTokenPresent = Boolean(getDemoToken())

  const toggleType = (key: string) => {
    setActiveTypes((prev) => {
      const next = new Set(prev)
      if (next.has(key)) next.delete(key)
      else next.add(key)
      return next
    })
  }

  const onMockGenerate = useCallback(() => {
    setError(null)
    if (activeTypes.size === 0) {
      message.warning('请至少选择一种题型')
      return
    }
    setGenerating(true)
    window.setTimeout(() => {
      const copies = FIXTURE_QUESTIONS.map((q, i) => ({
        ...q,
        id: newId(),
        difficulty,
        knowledge_points: kps.length ? kps : q.knowledge_points,
        source: '演示数据 · AI 生成未接通',
        typeLabel:
          QUESTION_TYPES.find((t) => activeTypes.has(t.key))?.label ??
          q.typeLabel,
        content:
          i === 0 && kps.length
            ? `${q.content}\n\n（知识点：${kps.join('、')}）`
            : q.content,
      }))
      setQuestions((prev) => [...copies, ...prev])
      setGenerating(false)
      message.info('已插入演示题目（generate API 未接通）')
    }, 600)
  }, [activeTypes, difficulty, kps])

  const onManualSubmit = () => {
    setError(null)
    if (!mqContent.trim()) {
      message.warning('请填写题目正文')
      return
    }
    const item: QuestionItem = {
      id: newId(),
      content: mqContent.trim(),
      answer: mqAnswer.trim() || undefined,
      knowledge_points: mqKps,
      difficulty: mqDiff,
      typeLabel: '手动录入',
      source: '手动',
      overall_status: 'passed',
      overall_message: '手动录入 · 尚未调用审核 API',
      audits: {
        coefficient_audit: { status: 'passed' },
        condition_audit: { status: 'passed' },
        product_audit: { status: 'passed' },
        structure_audit: { status: 'passed' },
      },
    }
    setQuestions((prev) => [item, ...prev])
    setMqContent('')
    setMqAnswer('')
    message.success('已加入出题区')
  }

  const onOcrStub = () => {
    message.warning('OCR 导入 API 未接通，请改用手动录入或演示生成')
  }

  const onAuditDemo = async () => {
    setError(null)
    if (!getDemoToken()) {
      message.info('未配置 VITE_DEMO_TOKEN / localStorage chemai_demo_token，保持演示徽章')
      return
    }
    try {
      const report = await auditEquation('2H2 + O2 -> 2H2O')
      if (!report) {
        message.info('无 token，跳过审核请求')
        return
      }
      const item: QuestionItem = {
        id: newId(),
        content: '审核演示：$\\ce{2H2 + O2 -> 2H2O}$',
        knowledge_points: ['化学方程式配平'],
        difficulty: 'easy',
        typeLabel: '审核演示',
        source: 'POST /api/question/audit',
        overall_status: report.overall_status,
        overall_message: report.overall_message ?? '来自真实审核 API',
        audits: reportToAudits(report),
      }
      setQuestions((prev) => [item, ...prev])
      message.success('已用真实审核结果生成卡片')
    } catch (e) {
      const msg = e instanceof Error ? e.message : '审核失败'
      setError(msg)
      message.error(msg)
    }
  }

  const tabItems = useMemo(
    () => [
      {
        key: 'workbench',
        label: '出题工作台',
        children: (
          <div>
            <div className="demo-banner">
              演示模式：AI 出题 / 题库 / 真题 / 考试写路径尚未接通后端。生成将插入本地演示数据
              {demoTokenPresent
                ? '；已检测到 demo token，可试用「审核演示」。'
                : '；配置 VITE_DEMO_TOKEN 后可调用真实审核 API。'}
            </div>

            <div className="src-mode-bar mb-4">
              {(
                [
                  ['ai', 'AI 生成'],
                  ['manual', '手动录入'],
                  ['ocr', 'OCR 导入'],
                ] as const
              ).map(([id, label]) => (
                <button
                  key={id}
                  type="button"
                  className={`src-mode-btn${mode === id ? ' active' : ''}`}
                  onClick={() => setMode(id)}
                >
                  {label}
                </button>
              ))}
            </div>

            {mode === 'ai' ? (
              <div className="workbench-card mb-4">
                <div className="mb-3 text-[13px] font-semibold">题型（可多选并设数量）</div>
                <div className="type-row mb-4 flex flex-wrap gap-2">
                  {QUESTION_TYPES.map((t) => (
                    <button
                      key={t.key}
                      type="button"
                      className={`type-chip${activeTypes.has(t.key) ? ' active' : ''}`}
                      onClick={() => toggleType(t.key)}
                    >
                      {t.label}
                      <InputNumber
                        size="small"
                        min={0}
                        max={20}
                        value={typeCounts[t.key]}
                        onClick={(e) => e.stopPropagation()}
                        onChange={(v) =>
                          setTypeCounts((prev) => ({
                            ...prev,
                            [t.key]: Number(v) || 0,
                          }))
                        }
                        style={{ width: 52 }}
                      />
                    </button>
                  ))}
                </div>
                <div className="mb-3 grid gap-3 md:grid-cols-2">
                  <div>
                    <div className="mb-1 text-[13px] font-semibold">难度</div>
                    <Select
                      className="w-full"
                      options={DIFFICULTIES}
                      value={difficulty}
                      onChange={setDifficulty}
                    />
                  </div>
                  <div>
                    <div className="mb-1 text-[13px] font-semibold">知识点</div>
                    <Select
                      mode="multiple"
                      className="w-full"
                      placeholder="搜索并多选知识点"
                      options={KP_OPTIONS.map((k) => ({ value: k, label: k }))}
                      value={kps}
                      onChange={setKps}
                      showSearch
                    />
                  </div>
                </div>
                <div className="mb-3 flex flex-wrap items-center gap-3">
                  <Checkbox
                    checked={useVariant}
                    onChange={(e) => setUseVariant(e.target.checked)}
                  >
                    基于真题生成变种题
                  </Checkbox>
                  <Select
                    allowClear
                    placeholder="保存目标题库（演示）"
                    className="min-w-[200px]"
                    value={folder}
                    onChange={setFolder}
                    options={[
                      { value: 'demo-folder', label: '演示题库' },
                      { value: 'new', label: '+ 新建题库（未接通）' },
                    ]}
                  />
                </div>
                <Space wrap>
                  <Button
                    type="primary"
                    style={{
                      background: 'var(--color-teal)',
                      borderColor: 'var(--color-teal)',
                    }}
                    loading={generating}
                    onClick={onMockGenerate}
                  >
                    {generating ? 'AI 正在生成…' : 'AI 出题（演示）'}
                  </Button>
                  <Button onClick={onAuditDemo}>审核演示</Button>
                </Space>
              </div>
            ) : null}

            {mode === 'manual' ? (
              <div className="workbench-card mb-4">
                <div className="mb-2 text-[13px] font-semibold">手动录入题目</div>
                <Input.TextArea
                  rows={4}
                  placeholder="题目正文（支持 $...$ / \\ce{...}）"
                  value={mqContent}
                  onChange={(e) => setMqContent(e.target.value)}
                  className="mb-2"
                />
                <Input
                  className="mb-2"
                  placeholder="答案（可选）"
                  value={mqAnswer}
                  onChange={(e) => setMqAnswer(e.target.value)}
                />
                <div className="mb-3 grid gap-3 md:grid-cols-2">
                  <Select
                    options={DIFFICULTIES}
                    value={mqDiff}
                    onChange={setMqDiff}
                  />
                  <Select
                    mode="multiple"
                    placeholder="知识点"
                    options={KP_OPTIONS.map((k) => ({ value: k, label: k }))}
                    value={mqKps}
                    onChange={setMqKps}
                  />
                </div>
                <Button type="primary" onClick={onManualSubmit}>
                  加入出题区
                </Button>
              </div>
            ) : null}

            {mode === 'ocr' ? (
              <div className="workbench-card mb-4">
                <div
                  className="ocr-dropzone cursor-pointer"
                  onClick={onOcrStub}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') onOcrStub()
                  }}
                  role="button"
                  tabIndex={0}
                >
                  <p className="m-0 text-[15px] font-medium text-[var(--color-text)]">
                    拖拽 JPG / PNG / PDF 到此处
                  </p>
                  <p className="mt-2 mb-0 text-[13px]">
                    OCR 导入 API 尚未接通。点击此处会提示改用手动录入，不会伪造识别成功。
                  </p>
                </div>
              </div>
            ) : null}

            {error ? (
              <Alert
                className="mb-3"
                type="error"
                showIcon
                message={error}
                action={
                  <Button size="small" onClick={() => setError(null)}>
                    关闭
                  </Button>
                }
              />
            ) : null}

            {generating ? (
              <div className="empty-panel mb-3">
                <p className="m-0">正在生成演示题目…</p>
              </div>
            ) : null}

            {!generating && questions.length === 0 && mode === 'ai' ? (
              <EmptyState
                title="出题区为空"
                description="配置题型和知识点，点击上方「AI 出题（演示）」开始；或切换到手动录入。"
              />
            ) : null}

            {!generating && questions.length === 0 && mode !== 'ai' ? (
              <EmptyState
                title="出题区为空"
                description={
                  mode === 'manual'
                    ? '填写题目后点击「加入出题区」。'
                    : 'OCR 接通前请使用手动录入或 AI 演示生成。'
                }
              />
            ) : null}

            {questions.map((q) => (
              <QuestionCard key={q.id} question={q} />
            ))}
          </div>
        ),
      },
      {
        key: 'bank',
        label: '题库管理',
        children: (
          <EmptyState
            title="题库尚未接通"
            description="请先在「出题工作台」生成或录入题目；题库文件夹 API（exam-bank）就绪后可在此浏览与批量操作。"
          />
        ),
      },
      {
        key: 'history',
        label: '历史真题库',
        children: (
          <EmptyState
            title="真题库浏览待接入"
            description="历史真题检索 API 就绪后，可按地区/年份浏览，并将真题设为变体蓝本或加入考试。"
          />
        ),
      },
      {
        key: 'exams',
        label: '考试列表',
        children: (
          <EmptyState
            title="暂无考试"
            description="考试创建/发布 API 就绪后，可在此创建考试并从题库或真题库选题加入。"
          />
        ),
      },
    ],
    [
      mode,
      activeTypes,
      typeCounts,
      difficulty,
      kps,
      useVariant,
      folder,
      mqContent,
      mqAnswer,
      mqDiff,
      mqKps,
      questions,
      generating,
      error,
      demoTokenPresent,
      onMockGenerate,
    ],
  )

  return (
    <div>
      <h1
        className="mb-4 text-[22px] font-bold"
        style={{ color: 'var(--color-oxford)' }}
      >
        考试工作台
      </h1>
      <Tabs
        activeKey={tab}
        onChange={(k) => setTab(k as WorkbenchTabKey)}
        items={tabItems}
        destroyOnHidden={false}
      />
    </div>
  )
}
