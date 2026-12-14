import type { QuestionItem } from '../types/question'

export const FIXTURE_QUESTIONS: QuestionItem[] = [
  {
    id: 'fx-1',
    content:
      '完成并配平下列反应：$\\ce{2H2 + O2 -> 2H2O}$。写出产物状态并说明反应条件。',
    options: ['A. 气体生成水', 'B. 液态水', 'C. 固体冰', 'D. 无法判断'],
    answer: 'B',
    analysis: '氢气在氧气中燃烧生成水，常温下产物为液态。',
    knowledge_points: ['氧化还原反应', '化学方程式配平'],
    difficulty: 'easy',
    typeLabel: '选择题',
    source: '演示数据',
    overall_status: 'passed',
    overall_message: '四维审核通过（演示）',
    audits: {
      coefficient_audit: { status: 'passed', message: '元素守恒' },
      condition_audit: { status: 'warning', message: '建议标注点燃条件' },
      product_audit: { status: 'passed' },
      structure_audit: { status: 'passed' },
    },
  },
  {
    id: 'fx-2',
    content:
      '下列方程式是否正确？$\\ce{H2 + O2 -> H2O}$（未配平示例，演示阻断）。',
    knowledge_points: ['化学方程式配平'],
    difficulty: 'medium',
    typeLabel: '填空题',
    source: '演示数据',
    overall_status: 'blocked',
    overall_message: '配平维度阻断（演示）',
    audits: {
      coefficient_audit: { status: 'blocked', message: '原子数不平衡' },
      condition_audit: { status: 'passed' },
      product_audit: { status: 'passed' },
      structure_audit: { status: 'passed' },
    },
  },
]

export const KP_OPTIONS = [
  '氧化还原反应',
  '化学方程式配平',
  '离子反应',
  '热化学方程式',
  '电化学',
  '有机官能团',
]

export const QUESTION_TYPES = [
  { key: 'choice', label: '选择题', defaultCount: 2 },
  { key: 'fill', label: '填空题', defaultCount: 1 },
  { key: 'calc', label: '计算题', defaultCount: 1 },
  { key: 'experiment', label: '实验题', defaultCount: 0 },
  { key: 'infer', label: '推断题', defaultCount: 0 },
] as const
