import { apiFetch } from './http'

export interface QuestionDto {
  id: number
  stem: string
  audit_status: string
  difficulty: string
  source: string
  exam_id?: number | null
}

export async function createQuestion(body: {
  stem: string
  answer?: string
  difficulty?: string
  source?: string
}): Promise<QuestionDto> {
  return apiFetch<QuestionDto>('/api/question', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function applyQuestionAudit(
  questionId: number,
  equation: string,
): Promise<{ id: number; audit_status: string }> {
  return apiFetch(`/api/question/${questionId}/audit`, {
    method: 'POST',
    body: JSON.stringify({ equation }),
  })
}
