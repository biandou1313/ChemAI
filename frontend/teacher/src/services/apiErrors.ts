import { ApiError } from './http'

const CODE_MESSAGES: Record<string, string> = {
  PUBLISH_GATE_FAILED: '发布失败：存在未审核或审核未通过的题目',
  EXAM_EMPTY: '发布失败：考试尚无题目',
  EXAM_FROZEN: '已发布考试不可再改题单',
  EXAM_NOT_DRAFT: '仅草稿状态可执行此操作',
  EXAM_FORBIDDEN: '无权操作该考试（非创建者）',
  SET_FORBIDDEN: '无权操作该题库集',
  PRESET_NOT_DELETABLE: '系统预设题库不可删除',
  PRESET_READONLY: '系统预设题库不可修改',
  QUESTION_ALREADY_ON_EXAM: '题目已挂在其他考试，无法重复挂考',
  QUESTION_NOT_FOUND: '题目不存在',
  SET_NOT_FOUND: '题库集不存在',
  EXAM_NOT_FOUND: '考试不存在',
  CLASS_NOT_FOUND: '班级不存在',
  CLASS_SCHOOL_MISMATCH: '班级不属于本校',
  AUTHENTICATION_REQUIRED: '请先登录（配置 demo token）',
  PERMISSION_DENIED: '权限不足',
}

export function formatApiError(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.status === 401) {
      return '未认证：请配置 VITE_DEMO_TOKEN 或 localStorage chemai_demo_token'
    }
    if (err.code && CODE_MESSAGES[err.code]) {
      return CODE_MESSAGES[err.code]
    }
    return err.message
  }
  if (err instanceof Error) return err.message
  return '未知错误'
}
