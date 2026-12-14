import { apiFetch } from './http'

export interface ExamDto {
  id: number
  class_id: number
  teacher_id: number | null
  title: string
  exam_type: string
  exam_date: string | null
  status: string
  published_at: string | null
  question_count: number
  participant_count: number
  created_at: string | null
}

export interface ExamQuestionDto {
  id: number
  stem: string
  audit_status: string
  difficulty: string
  source: string
}

export async function listExams(): Promise<ExamDto[]> {
  const data = await apiFetch<{ items: ExamDto[] }>('/api/exam')
  return data.items ?? []
}

export async function createExam(body: {
  class_id: number
  title: string
  exam_type?: string
}): Promise<ExamDto> {
  return apiFetch<ExamDto>('/api/exam', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function listExamQuestions(examId: number): Promise<ExamQuestionDto[]> {
  const data = await apiFetch<{ items: ExamQuestionDto[] }>(
    `/api/exam/${examId}/questions`,
  )
  return data.items ?? []
}

export async function attachQuestions(
  examId: number,
  body: { question_ids?: number[]; set_id?: number },
): Promise<number[]> {
  const data = await apiFetch<{ attached: number[] }>(`/api/exam/${examId}/questions`, {
    method: 'POST',
    body: JSON.stringify(body),
  })
  return data.attached ?? []
}

export async function publishExam(examId: number): Promise<ExamDto> {
  return apiFetch<ExamDto>(`/api/exam/${examId}/publish`, { method: 'POST' })
}

export async function deleteExam(examId: number): Promise<void> {
  await apiFetch<void>(`/api/exam/${examId}`, { method: 'DELETE' })
}
