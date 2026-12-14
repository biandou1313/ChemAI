export type DimensionStatus = 'passed' | 'warning' | 'blocked' | 'failed'

export type OverallStatus = 'passed' | 'blocked'

export type DimensionKey =
  | 'coefficient_audit'
  | 'condition_audit'
  | 'product_audit'
  | 'structure_audit'

export interface DimensionResult {
  status: DimensionStatus
  message?: string
}

export interface QuestionItem {
  id: string
  content: string
  options?: string[]
  answer?: string
  analysis?: string
  knowledge_points: string[]
  difficulty: 'easy' | 'medium' | 'hard' | 'competition'
  typeLabel: string
  source: string
  overall_status: OverallStatus
  overall_message?: string
  audits: Record<DimensionKey, DimensionResult>
}

export type SourceMode = 'ai' | 'manual' | 'ocr'

export type WorkbenchTabKey = 'workbench' | 'bank' | 'history' | 'exams'
