import { apiFetch } from './http'

export interface QuestionSetDto {
  id: number
  name: string
  teacher_id: number | null
  region: string | null
  year: number | null
  description: string | null
  source_note: string | null
  is_system_preset: boolean
  created_at: string | null
}

export interface SetQuestionDto {
  id: number
  stem: string
  audit_status: string
  difficulty: string
  source: string
}

export async function listExamSets(): Promise<QuestionSetDto[]> {
  const data = await apiFetch<{ items: QuestionSetDto[] }>('/api/exam-bank/exam-sets')
  return data.items ?? []
}

export async function createExamSet(body: {
  name: string
  region?: string
  year?: number
  description?: string
}): Promise<QuestionSetDto> {
  return apiFetch<QuestionSetDto>('/api/exam-bank/exam-sets', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function deleteExamSet(setId: number): Promise<void> {
  await apiFetch<void>(`/api/exam-bank/exam-sets/${setId}`, { method: 'DELETE' })
}

export async function listSetQuestions(setId: number): Promise<SetQuestionDto[]> {
  const data = await apiFetch<{ items: SetQuestionDto[] }>(
    `/api/exam-bank/exam-sets/${setId}/questions`,
  )
  return data.items ?? []
}

export async function importQuestions(
  setId: number,
  questionIds: number[],
): Promise<number[]> {
  const data = await apiFetch<{ imported: number[] }>(
    `/api/exam-bank/exam-sets/${setId}/import-questions`,
    {
      method: 'POST',
      body: JSON.stringify({ question_ids: questionIds }),
    },
  )
  return data.imported ?? []
}

export async function unlinkQuestion(setId: number, questionId: number): Promise<void> {
  await apiFetch<void>(`/api/exam-bank/exam-sets/${setId}/questions/${questionId}`, {
    method: 'DELETE',
  })
}
